"""database.py - SQLite layer. All SQL lives here, always parameterized (?)."""
import sqlite3
from contextlib import contextmanager

from catalog import CATALOG
from models import Order, make_product

SCHEMA = """
CREATE TABLE IF NOT EXISTS categories (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT    NOT NULL UNIQUE,
    account_label TEXT    NOT NULL
);

CREATE TABLE IF NOT EXISTS products (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    category_id  INTEGER NOT NULL REFERENCES categories(id),
    name         TEXT    NOT NULL,
    usual_price  INTEGER NOT NULL CHECK (usual_price > 0),
    price        INTEGER NOT NULL CHECK (price > 0 AND price <= usual_price),
    UNIQUE (category_id, name)
);

CREATE TABLE IF NOT EXISTS orders (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id  INTEGER NOT NULL REFERENCES products(id),
    account     TEXT    NOT NULL CHECK (length(trim(account)) > 0),
    price_paid  INTEGER NOT NULL CHECK (price_paid > 0),
    created_at  TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""

PRODUCT_SELECT = """
SELECT p.id, c.name, c.account_label, p.name, p.usual_price, p.price
FROM products p JOIN categories c ON c.id = p.category_id
"""

ORDER_SELECT = """
SELECT o.id, o.account, o.price_paid, o.created_at,
       p.id, c.name, c.account_label, p.name, p.usual_price, p.price
FROM orders o
JOIN products   p ON p.id = o.product_id
JOIN categories c ON c.id = p.category_id
"""


class Database:
    def __init__(self, path="topup.db"):
        self.conn = sqlite3.connect(path)
        self.conn.execute("PRAGMA foreign_keys = ON")   # SQLite ignores FKs unless asked
        self._create_tables()
        self._seed_catalog()

    # ---------- connection / transaction management ----------

    @contextmanager
    def _transaction(self):
        """commit() if the block succeeds, rollback() if anything fails."""
        try:
            yield self.conn
            self.conn.commit()
        except Exception:
            self.conn.rollback()
            raise

    def close(self):
        self.conn.close()

    def _create_tables(self):
        with self._transaction() as conn:
            conn.executescript(SCHEMA)

    def _seed_catalog(self):
        """Copy catalog.py into the tables, only if they are still empty."""
        if self.conn.execute("SELECT COUNT(*) FROM categories").fetchone()[0]:
            return
        with self._transaction() as conn:
            for category, (label, items) in CATALOG.items():
                cur = conn.execute(
                    "INSERT INTO categories (name, account_label) VALUES (?, ?)",
                    (category, label))
                for name, usual, price in items:
                    conn.execute(
                        "INSERT INTO products (category_id, name, usual_price, price) "
                        "VALUES (?, ?, ?, ?)", (cur.lastrowid, name, usual, price))

    # ---------- catalog reads ----------

    def get_categories(self):
        rows = self.conn.execute("SELECT name FROM categories ORDER BY id").fetchall()
        return [r[0] for r in rows]

    def get_products(self, category):
        rows = self.conn.execute(
            PRODUCT_SELECT + " WHERE c.name = ? ORDER BY p.id", (category,)).fetchall()
        return [make_product(*r) for r in rows]

    def get_product(self, product_id):
        row = self.conn.execute(
            PRODUCT_SELECT + " WHERE p.id = ?", (product_id,)).fetchone()
        if row is None:
            raise ValueError("Please select an amount first.")
        return make_product(*row)

    # ---------- CRUD on orders ----------

    @staticmethod
    def _row_to_order(row):
        order_id, account, price_paid, created_at = row[:4]
        return Order(order_id, make_product(*row[4:]), account, price_paid, created_at)

    def create_order(self, product_id, account):
        """CREATE: validate with the product's own rules, then INSERT."""
        product = self.get_product(product_id)
        account = product.validate_account(account)
        with self._transaction() as conn:
            cur = conn.execute(
                "INSERT INTO orders (product_id, account, price_paid) VALUES (?, ?, ?)",
                (product.id, account, product.price))
        return self.get_order(cur.lastrowid)

    def get_orders(self):
        """READ (all)."""
        rows = self.conn.execute(ORDER_SELECT + " ORDER BY o.id").fetchall()
        return [self._row_to_order(r) for r in rows]

    def get_order(self, order_id):
        """READ (one)."""
        row = self.conn.execute(ORDER_SELECT + " WHERE o.id = ?", (order_id,)).fetchone()
        if row is None:
            raise KeyError(f"Order {order_id} not found.")
        return self._row_to_order(row)

    def update_order(self, order_id, product_id, account):
        """UPDATE: change product/account and re-price the order."""
        self.get_order(order_id)                       # KeyError if missing
        product = self.get_product(product_id)
        account = product.validate_account(account)
        with self._transaction() as conn:
            conn.execute(
                "UPDATE orders SET product_id = ?, account = ?, price_paid = ? WHERE id = ?",
                (product.id, account, product.price, order_id))
        return self.get_order(order_id)

    def delete_order(self, order_id):
        """DELETE."""
        self.get_order(order_id)                       # KeyError if missing
        with self._transaction() as conn:
            conn.execute("DELETE FROM orders WHERE id = ?", (order_id,))

    # ---------- summary ----------

    def total_sales(self):
        return self.conn.execute(
            "SELECT COALESCE(SUM(price_paid), 0) FROM orders").fetchone()[0]

    def order_count(self):
        return self.conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
