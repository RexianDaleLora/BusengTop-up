"""catalog.py - starting product data.

This is only the *seed data*. On first run, database.py copies it into the
SQLite tables `categories` and `products`; after that the database is the
source of truth.

category -> (label for the account field, [(item name, usual price, our price), ...])
"""

CATALOG = {
    "Game credits": ("Player ID", [
        ("50 Gems", 49, 44),
        ("150 Gems", 149, 134),
        ("500 Gems", 499, 449),
        ("1,000 Gems", 999, 899),
    ]),
    "Mobile load": ("Mobile number", [
        ("P50 load", 50, 48),
        ("P100 load", 100, 96),
        ("P300 load", 300, 288),
    ]),
    "Gift cards": ("Email", [
        ("P200 card", 200, 190),
        ("P500 card", 500, 475),
    ]),
}
