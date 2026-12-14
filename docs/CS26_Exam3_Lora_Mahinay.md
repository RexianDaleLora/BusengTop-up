# Buseng Top-Up Store — Technical Documentation

## 1. Project Information

| Field | Value |
|---|---|
| Project title | Buseng Top-Up Store |
| Student names | Lora, Rexian Dale; Mahinay, Lence Travis |
| Course / Section | CS 26 – Software Development Fundamentals |
| Examination | Exam 3 – Technical Documentation |
| Submission date | 10/01/26 |
| Python version | 3.15.2 |
| PyQt version | 6.12.1 |
| Repository | https://github.com/RexianDaleLora/BusengTop-up/tree/main |

**Project structure**

```text
BusengTop-up/
├── main.py            # starts the app
├── gui.py             # PyQt6 window (MainWindow)
├── models.py          # OOP classes: Product, GameCredit, MobileLoad, GiftCard, Order
├── database.py        # SQLite layer (all SQL lives here)
├── catalog.py         # starting product data (seed)
├── requirements.txt   # PyQt6>=6.5
├── tests/
│   └── test_database.py
└── docs/
    └── CS26_Exam3_Lora_Mahinay.md
```

**How to run**

```text
pip install -r requirements.txt
python main.py              # start the app (creates topup.db on first run)
python -m unittest -v       # run the automated tests
```

## 2. System Overview and Objectives

**The problem.** Many small top-up sellers write their sales in chats or notebooks. Because of this, prices get mixed up, buyers' account details are typed wrong, and it is hard to know the total sales.

**Who will use it.** A shop owner or a staff member who sells game credits, mobile load, and gift cards.

**What it does.** Our app is a desktop program. It saves each sale with the right price, checks the buyer's account detail, and keeps all records in a database so they are not lost when the app closes.

**Objectives**

1. Keep products and orders in an organized SQLite database that has rules (constraints) to protect the data.
2. Use OOP so each product type checks its own account format (for example, a game Player ID is different from an email).
3. Make a PyQt6 window where the user can add, view, edit, and delete orders.
4. Show clear error messages for wrong input, and never save an order that is only half done.

**Input → Process → Output**

| Input | Process | Output |
|---|---|---|
| Category, amount, and account detail | Check the account, find the price, then INSERT / UPDATE / DELETE in the database | Updated order table, total sales, and a message box |

**What is finished and what is not**

| Feature | Status |
|---|---|
| Add, view, update, and delete orders | Done |
| Account check for each category | Done |
| Saving the price at the time of sale (`price_paid`) | Done |
| Total sales summary | Done |
| Adding or editing products from the window | **Not done** (future work) |
| Real payment | **Not done** (the app is a demo only) |
| Login for different users | **Not done** (future work) |

## 3. Functional Requirements and Workflow

| ID | Requirement |
|---|---|
| FR1 | The system lists the categories and their amounts from the database. |
| FR2 | The system creates an order from a chosen amount and an account detail. |
| FR3 | The system checks the account detail based on the category. |
| FR4 | The system shows all saved orders and the total sales. |
| FR5 | The system updates an order and works out its price again. |
| FR6 | The system deletes an order only after the user confirms. |
| FR7 | The system keeps the data after the app is closed. |

**Workflow: adding an order**

1. The user picks a category. The `currentTextChanged` signal fires and `refresh_items()` loads the products from SQLite.
2. The user picks an amount. The `currentRowChanged` signal fires and `update_total()` shows the price and how much the buyer saves.
3. The user types the account detail and clicks **Add order**.
4. `add_order()` calls `Database.create_order(product_id, account)`.
5. `create_order` loads the `Product` object and calls its `validate_account()`.
6. If the account is valid, an `INSERT` runs inside a transaction and is committed.
7. The window refreshes the table and total, clears the form, and shows a success message.
8. If the account is not valid, a `ValueError` is raised, nothing is saved, and a warning box shows the message.

## 4. OOP Design

### 4.1 Classes, Attributes, and Methods

```mermaid
classDiagram
    class Product {
        +id
        +category
        +account_label
        +name
        +usual_price
        -_price
        +price
        +savings
        +validate_account(account)
    }
    Product <|-- GameCredit
    Product <|-- MobileLoad
    Product <|-- GiftCard
    class Order {
        +id
        +product
        +account
        +price_paid
        +created_at
    }
    class Database {
        +conn
        +create_order()
        +get_orders()
        +get_order()
        +update_order()
        +delete_order()
        +total_sales()
    }
    class MainWindow {
        +db
        +products
        +add_order()
        +update_order()
        +delete_order()
    }
    Order o-- Product
    Database ..> Product : builds
    Database ..> Order : builds
    MainWindow --> Database : uses
```

If the diagram does not show in your preview, read it like this: `GameCredit`, `MobileLoad`, and `GiftCard` inherit from `Product`. An `Order` holds one `Product`. `Database` creates the `Product` and `Order` objects. `MainWindow` uses `Database`.

| Class | What it is for | Key attributes | Key methods |
|---|---|---|---|
| `Product` | Something we sell; has the basic account check | `id`, `name`, `usual_price`, `_price`, `account_label` | `price`, `savings`, `validate_account()` |
| `GameCredit` | Game credits; checks the Player ID | (inherited) | `validate_account()` |
| `MobileLoad` | Mobile load; checks the PH mobile number | (inherited) | `validate_account()` |
| `GiftCard` | Gift cards; checks the email | (inherited) | `validate_account()` |
| `Order` | One sale record | `id`, `product`, `account`, `price_paid`, `created_at` | — |
| `Database` | Owns the SQLite connection and all the SQL | `conn` | `create_order()`, `get_orders()`, `update_order()`, `delete_order()` |
| `MainWindow` | The PyQt6 screen and its event handlers | `db`, `products`, widgets | `add_order()`, `update_order()`, `delete_order()`, `refresh_table()` |

### 4.2 Encapsulation, Inheritance, and Polymorphism

**Objects and constructors.** We create product objects from database rows using one factory function. This way, the rest of the program does not need to decide which subclass to use.

```python
def make_product(product_id, category, account_label, name, usual_price, price):
    cls = PRODUCT_CLASSES.get(category, Product)
    return cls(product_id, category, account_label, name, usual_price, price)
```

`Product.__init__` is the constructor. It saves the price in `_price`.

**Encapsulation.** The price is kept in `_price` and can only be read through a read-only property. This stops other code from changing a product's price by mistake.

```python
@property
def price(self):
    return self._price
```

In Python, `_price` is only private by naming habit. It is not truly hidden. This is a limit of the language.

**Inheritance.** `GameCredit`, `MobileLoad`, and `GiftCard` reuse everything from `Product`. They only add their own account rule. Each one first calls the parent check (is it empty?) and then adds its own check.

```python
class GiftCard(Product):
    def validate_account(self, account):
        account = super().validate_account(account)
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", account):
            raise ValueError("Enter a valid email address.")
        return account
```

**Polymorphism.** `Database.create_order` calls `product.validate_account(account)` and does not care what type of product it is. The same line of code checks a Player ID, a mobile number, or an email, depending on the object. If we want a new category later, we add a new subclass and do not need to change `create_order`.

**How the classes work together in a sale.** `MainWindow.add_order` calls `Database.create_order`. That calls `Database.get_product`, which builds the right `Product` subclass. Then `validate_account()` runs, the `INSERT` runs, and `get_order` builds an `Order`. Last, the window refreshes.

## 5. SQLite Database Design

### 5.1 Tables and Relationships

The database file is `topup.db`. It is created automatically when the app starts. We turn on foreign keys with `PRAGMA foreign_keys = ON` because SQLite ignores them by default.

```mermaid
erDiagram
    categories ||--o{ products : has
    products ||--o{ orders : "is sold in"
    categories {
        INTEGER id PK
        TEXT name
        TEXT account_label
    }
    products {
        INTEGER id PK
        INTEGER category_id FK
        TEXT name
        INTEGER usual_price
        INTEGER price
    }
    orders {
        INTEGER id PK
        INTEGER product_id FK
        TEXT account
        INTEGER price_paid
        TEXT created_at
    }
```

One category has many products. One product can be in many orders.

```sql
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
    created_at  TEXT    NOT NULL DEFAULT (datetime('now', 'localtime'))
);
```

**Why `price_paid` is separate from `products.price`:** if a product's price changes later, old sales still show the amount that was really charged.

**Why `created_at` uses `localtime`:** SQLite's plain `CURRENT_TIMESTAMP` saves UTC time, so the date would be 8 hours behind in the Philippines. See section 8.4.

### 5.2 CRUD Operations and Transactions

| Operation | Function | Parameterized SQL |
|---|---|---|
| Create | `Database.create_order` | `INSERT INTO orders (product_id, account, price_paid) VALUES (?, ?, ?)` |
| Read (all) | `Database.get_orders` | `SELECT ... FROM orders o JOIN products p ... JOIN categories c ... ORDER BY o.id` |
| Read (one) | `Database.get_order` | the same `SELECT` with `WHERE o.id = ?` |
| Update | `Database.update_order` | `UPDATE orders SET product_id = ?, account = ?, price_paid = ? WHERE id = ?` |
| Delete | `Database.delete_order` | `DELETE FROM orders WHERE id = ?` |
| Summary | `Database.total_sales` | `SELECT COALESCE(SUM(price_paid), 0) FROM orders` |

All values go in through `?` placeholders. We never build SQL by joining strings, so this protects against SQL injection.

**Connection management.** One connection is opened in `Database.__init__`. It is closed by `close()` when the window exits.

**commit and rollback.** Every write runs inside this context manager. If everything works, it commits. If something fails, it rolls back so nothing is half saved.

```python
@contextmanager
def _transaction(self):
    try:
        yield self.conn
        self.conn.commit()
    except Exception:
        self.conn.rollback()
        raise
```

**Error handling.** A wrong input raises `ValueError`, and a missing order raises `KeyError`. A database problem raises `sqlite3.Error`. The window catches it and shows a "Database error" message box.

## 6. PyQt GUI Design and Integration

The app has **one main window** (`MainWindow`). The top part is the order form and the bottom part is the order table.

| Control | Widget | Purpose |
|---|---|---|
| Category | `QComboBox` | Choose the product category |
| Amount | `QListWidget` | Choose the amount; shows our price and the usual price |
| Account | `QLineEdit` | Type the Player ID, mobile number, or email (the label changes per category) |
| Add / Update / Delete / Clear | `QPushButton` | Do the CRUD actions and reset the form |
| Orders | `QTableWidget` | Shows saved orders; clicking a row loads it into the form |
| Totals | `QLabel` | Shows the selected total, the number of orders, and total sales |

**Layout.** We use a `QVBoxLayout` for the whole window and a `QHBoxLayout` for the row of buttons.

**Signals and slots**

| Signal | Slot |
|---|---|
| `category.currentTextChanged` | `refresh_items` |
| `item_list.currentRowChanged` | `update_total` |
| `add_btn.clicked` | `add_order` |
| `update_btn.clicked` | `update_order` |
| `delete_btn.clicked` | `delete_order` |
| `clear_btn.clicked` | `clear_form` |
| `table.itemSelectionChanged` | `on_row_select` |

**Validation and messages to the user.** If the account is empty or wrong, no amount is chosen, or no row is selected, the app shows a warning box (`QMessageBox.warning`). If the database fails, it shows an error box (`QMessageBox.critical`). When an action works, it shows an information box (`QMessageBox.information`).

## 7. Implemented Functions

| Function | File | What it does |
|---|---|---|
| `get_categories`, `get_products` | `database.py` | Loads the catalog from SQLite |
| `create_order` | `database.py` | Checks the account and inserts an order |
| `get_orders`, `get_order` | `database.py` | Reads orders (using joins) |
| `update_order` | `database.py` | Edits an order and works out its price again |
| `delete_order` | `database.py` | Removes an order |
| `total_sales`, `order_count` | `database.py` | Gives the summary numbers |
| `validate_account` | `models.py` | Checks the account for each category |
| `refresh_table`, `on_row_select` | `gui.py` | Shows the data and loads a row into the form |

## 8. Testing, Debugging, and Results

### 8.1 Automated tests (OOP and SQLite layer)

We ran the tests with `python -m unittest -v`. **Result: 14 tests ran and all 14 passed.** Tests T13 and T14 were added after the bugs found in section 8.4.

| Test ID | Feature | Input / precondition | Expected result | Actual result | Status |
|---|---|---|---|---|---|
| T01 | Seeding and classes | Empty database | 3 categories; products are the correct subclasses | As expected | Pass |
| T02 | Create | 50 Gems, `"  Player_01 "` | Order 1 saved, spaces removed from account, price 44 | As expected | Pass |
| T03 | Read and total | P44 order + P48 order | 2 orders, total 92 | As expected | Pass |
| T04 | Update | Change to P200 card | Price becomes 190 | As expected | Pass |
| T05 | Delete | Delete order 1 | Count is 0; reading it raises `KeyError` | As expected | Pass |
| T06 | Empty account | `"   "` | `ValueError`; nothing saved | As expected | Pass |
| T07 | Bad mobile number | `"12345"` | `ValueError`; nothing saved | As expected | Pass |
| T08 | Bad email | `"not-an-email"` | `ValueError` | As expected | Pass |
| T09 | No amount chosen | product id 0 | `ValueError` | As expected | Pass |
| T10 | Missing order | delete id 999 | `KeyError` | As expected | Pass |
| T11 | Foreign key | order with product 9999 | `IntegrityError` | As expected | Pass |
| T12 | Rollback | 2 inserts, the 2nd breaks a CHECK | `IntegrityError`; 1st insert is undone | As expected | Pass |
| T13 | Local time | Add an order, compare `created_at` with `datetime.now()` | Difference is under 5 seconds | As expected | Pass |
| T14 | Non-ASCII digits | `"09"` + 9 Arabic-Indic zeros | `ValueError`; nothing saved | As expected | Pass |

Output from our test run:

```text
test_T01_seed_and_polymorphic_classes (tests.test_database.TopUpTests.test_T01_seed_and_polymorphic_classes) ... ok
test_T02_create_order (tests.test_database.TopUpTests.test_T02_create_order) ... ok
test_T03_read_total_sales (tests.test_database.TopUpTests.test_T03_read_total_sales) ... ok
test_T04_update_recalculates_price (tests.test_database.TopUpTests.test_T04_update_recalculates_price) ... ok
test_T05_delete_order (tests.test_database.TopUpTests.test_T05_delete_order) ... ok
test_T06_empty_account_rejected (tests.test_database.TopUpTests.test_T06_empty_account_rejected) ... ok
test_T07_bad_mobile_number_rejected (tests.test_database.TopUpTests.test_T07_bad_mobile_number_rejected) ... ok
test_T08_bad_email_rejected (tests.test_database.TopUpTests.test_T08_bad_email_rejected) ... ok
test_T09_no_product_selected (tests.test_database.TopUpTests.test_T09_no_product_selected) ... ok
test_T10_delete_missing_order (tests.test_database.TopUpTests.test_T10_delete_missing_order) ... ok
test_T11_foreign_key_enforced (tests.test_database.TopUpTests.test_T11_foreign_key_enforced) ... ok
test_T12_rollback_on_failure (tests.test_database.TopUpTests.test_T12_rollback_on_failure) ... ok
test_T13_created_at_uses_local_time (tests.test_database.TopUpTests.test_T13_created_at_uses_local_time) ... ok
test_T14_non_ascii_digits_rejected (tests.test_database.TopUpTests.test_T14_non_ascii_digits_rejected) ... ok

----------------------------------------------------------------------
Ran 14 tests in 0.010s

OK
```

### 8.2 Manual GUI tests

| Test ID | Feature | Input / precondition | Expected result | Actual result | Status | Evidence |
|---|---|---|---|---|---|---|
| G01 | Add order | Game credits, 50 Gems, `Player_01`, click Add | A new row appears; total sales is 44; info box shows | As expected | Pass | `screenshots/G01_add_order.png` |
| G02 | Invalid input | Mobile load, P50 load, `12345`, click Add | Warning box shows; no new row | As expected | Pass | `screenshots/G02_invalid_input.png` |
| G03 | Update | Click a row, change the amount, click Update | The row's price changes; totals update | As expected | Pass | `screenshots/G03_update.png` |
| G04 | Delete | Click a row, click Delete, choose Yes | The row is removed | As expected | Pass | `screenshots/G04_delete.png` |
| G05 | Persistence | Add an order, close the app, open it again | The order is still in the table | As expected | Pass | `screenshots/G05_persistence.png` |

### 8.3 Verification investigation

**Question:** Does SQLite itself enforce the foreign key and rollback rules, or is it only our Python code?

**What we checked.** Tests T11 and T12 skip our Python checks and write to the database directly. T11 inserts an order for a product that does not exist. T12 runs two inserts in one transaction, and the second one breaks a `CHECK` rule.

**What we saw.** T11 raised `sqlite3.IntegrityError`. This shows the foreign key is working, because `PRAGMA foreign_keys = ON` runs every time we connect. In T12, the order count did not change, which shows `rollback()` undid the first insert.

**Conclusion.** The database protects the data by itself, not only the window. We did not find a defect in this part.

### 8.4 Debugging log

**Symptom.** After adding an order, the Date column in the table showed a time 8 hours earlier than the real time on our computer.

**What we checked.**

1. We looked at the `orders` table schema. The `created_at` column used `DEFAULT CURRENT_TIMESTAMP`.
2. We read the SQLite documentation. `CURRENT_TIMESTAMP` gives UTC time, not local time.
3. We ran a small script that saves an order and prints `created_at` next to `datetime.now()`.

**Evidence (before the fix).**

```text
Date saved in orders.created_at : 2026-12-04 14:53:46
Real local time on this computer: 2026-12-04 22:53:46
```

**Cause.** SQLite saved the time in UTC. The Philippines is UTC+8, so the saved time was 8 hours behind.

**Fix.** We changed the column default in `database.py` to `DEFAULT (datetime('now', 'localtime'))`. We also deleted the old `topup.db`, because SQLite keeps the old table design if the table already exists.

**Retest.** Both times now match:

```text
Date saved in orders.created_at : 2026-12-04 22:53:53
Real local time on this computer: 2026-12-04 22:53:53
```

We added test **T13** so this bug cannot come back.

**A second problem found in the same check.** `MobileLoad` used `\d` in its regex. In Python, `\d` also matches digits from other scripts, so `09` followed by nine Arabic-Indic digits was accepted. We changed it to `[0-9]` in `models.py` and added test **T14**. T14 fails with the old `\d` pattern and passes with `[0-9]`, and the fake number is now rejected. After both fixes, all 14 tests pass.

## 9. Conclusion and Limitations

**What we achieved.** Our app uses OOP (inheritance, polymorphism, and encapsulation), a three-table SQLite database with constraints and transactions, and a PyQt6 window for create, read, update, and delete.

**Limitations**

- Products cannot be added or edited in the window. They can only be changed in `catalog.py` before the first run. *Not done.*
- There is no payment, login, or receipt printing. *Not done.*
- Encapsulation depends on a naming habit (`_price`). Python does not really block access.
- The account checks are simple (for example, the PH mobile format is `09XXXXXXXXX`). They do not check if the account really exists.
- We tested the window by hand. Only the OOP and SQLite parts have automated tests.

## 10. References

- Python `sqlite3` documentation — https://docs.python.org/3/library/sqlite3.html
- Qt for Python (PyQt6/PySide6) documentation — https://doc.qt.io/qtforpython-6/
- Riverbank PyQt6 documentation — https://www.riverbankcomputing.com/static/Docs/PyQt6/
