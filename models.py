"""models.py - the classes (OOP layer) of the top-up store.

Product            base class (encapsulated price, default account check)
 |- GameCredit     account = Player ID
 |- MobileLoad     account = PH mobile number
 |- GiftCard       account = email address
Order              one sale, holding the Product that was bought
"""
import re


class Product:
    """Something we sell. Subclasses change HOW the buyer's account is validated."""

    def __init__(self, product_id, category, account_label, name, usual_price, price):
        self.id = product_id
        self.category = category
        self.account_label = account_label
        self.name = name
        self.usual_price = usual_price
        self._price = price              # "private" by convention: read through .price

    # --- encapsulation: price is read-only from outside ---
    @property
    def price(self):
        return self._price

    @property
    def savings(self):
        return self.usual_price - self._price

    # --- polymorphism: every subclass overrides this ---
    def validate_account(self, account):
        """Return the cleaned account text or raise ValueError."""
        account = account.strip()
        if not account:
            raise ValueError(f"{self.account_label} cannot be empty.")
        return account

    def __str__(self):
        return f"{self.name}  -  P{self.price}  (usual P{self.usual_price})"


class GameCredit(Product):
    def validate_account(self, account):
        account = super().validate_account(account)
        if not re.fullmatch(r"[A-Za-z0-9_]{4,20}", account):
            raise ValueError("Player ID must be 4-20 letters, numbers or underscores.")
        return account


class MobileLoad(Product):
    def validate_account(self, account):
        account = super().validate_account(account).replace(" ", "").replace("-", "")
        if not re.fullmatch(r"09\d{9}", account):
            raise ValueError("Mobile number must look like 09123456789.")
        return account


class GiftCard(Product):
    def validate_account(self, account):
        account = super().validate_account(account)
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", account):
            raise ValueError("Enter a valid email address.")
        return account


# category name (as stored in the database) -> class that represents it
PRODUCT_CLASSES = {
    "Game credits": GameCredit,
    "Mobile load": MobileLoad,
    "Gift cards": GiftCard,
}


def make_product(product_id, category, account_label, name, usual_price, price):
    """Factory: build the right Product subclass for a database row."""
    cls = PRODUCT_CLASSES.get(category, Product)
    return cls(product_id, category, account_label, name, usual_price, price)


class Order:
    """One sale. `price_paid` is saved at purchase time so later price changes
    never rewrite sales history."""

    def __init__(self, order_id, product, account, price_paid, created_at=""):
        self.id = order_id
        self.product = product
        self.account = account
        self.price_paid = price_paid
        self.created_at = created_at
