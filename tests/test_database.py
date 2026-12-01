"""Automated tests for the OOP + SQLite layers (no GUI needed).
Run from the project folder:  python -m unittest -v
"""
import sqlite3
import unittest

from database import Database
from models import GameCredit, GiftCard, MobileLoad, Product


class TopUpTests(unittest.TestCase):
    def setUp(self):
        self.db = Database(":memory:")            # fresh empty database per test
        self.game = self.db.get_products("Game credits")[0]    # 50 Gems, P44
        self.load = self.db.get_products("Mobile load")[0]     # P50 load, P48
        self.card = self.db.get_products("Gift cards")[0]      # P200 card, P190

    def tearDown(self):
        self.db.close()

    # --- seeding / OOP ---
    def test_T01_seed_and_polymorphic_classes(self):
        self.assertEqual(self.db.get_categories(), ["Game credits", "Mobile load", "Gift cards"])
        self.assertIsInstance(self.game, GameCredit)
        self.assertIsInstance(self.load, MobileLoad)
        self.assertIsInstance(self.card, GiftCard)
        self.assertTrue(all(isinstance(p, Product) for p in (self.game, self.load, self.card)))

    # --- CRUD ---
    def test_T02_create_order(self):
        order = self.db.create_order(self.game.id, "  Player_01 ")
        self.assertEqual((order.id, order.account, order.price_paid), (1, "Player_01", 44))
        self.assertEqual(self.db.order_count(), 1)

    def test_T03_read_total_sales(self):
        self.db.create_order(self.game.id, "Player_01")
        self.db.create_order(self.load.id, "09123456789")
        self.assertEqual(self.db.total_sales(), 44 + 48)
        self.assertEqual(len(self.db.get_orders()), 2)

    def test_T04_update_recalculates_price(self):
        order = self.db.create_order(self.game.id, "Player_01")
        updated = self.db.update_order(order.id, self.card.id, "me@mail.com")
        self.assertEqual((updated.product.name, updated.price_paid), ("P200 card", 190))

    def test_T05_delete_order(self):
        order = self.db.create_order(self.game.id, "Player_01")
        self.db.delete_order(order.id)
        self.assertEqual(self.db.order_count(), 0)
        with self.assertRaises(KeyError):
            self.db.get_order(order.id)

    # --- invalid / boundary input ---
    def test_T06_empty_account_rejected(self):
        with self.assertRaises(ValueError):
            self.db.create_order(self.game.id, "   ")
        self.assertEqual(self.db.order_count(), 0)

    def test_T07_bad_mobile_number_rejected(self):
        with self.assertRaises(ValueError):
            self.db.create_order(self.load.id, "12345")
        self.assertEqual(self.db.order_count(), 0)

    def test_T08_bad_email_rejected(self):
        with self.assertRaises(ValueError):
            self.db.create_order(self.card.id, "not-an-email")

    def test_T09_no_product_selected(self):
        with self.assertRaises(ValueError):
            self.db.create_order(0, "Player_01")

    def test_T10_delete_missing_order(self):
        with self.assertRaises(KeyError):
            self.db.delete_order(999)

    # --- verification investigation: are database constraints really enforced? ---
    def test_T11_foreign_key_enforced(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.conn.execute(
                "INSERT INTO orders (product_id, account, price_paid) VALUES (9999, 'x', 10)")

    def test_T12_rollback_on_failure(self):
        before = self.db.order_count()
        with self.assertRaises(sqlite3.IntegrityError):
            with self.db._transaction() as conn:
                conn.execute(
                    "INSERT INTO orders (product_id, account, price_paid) VALUES (?, 'ok', 10)",
                    (self.game.id,))
                conn.execute(    # violates CHECK (price_paid > 0) -> whole block rolled back
                    "INSERT INTO orders (product_id, account, price_paid) VALUES (?, 'bad', 0)",
                    (self.game.id,))
        self.assertEqual(self.db.order_count(), before)


if __name__ == "__main__":
    unittest.main()
