# Buseng Top-Up Store

A desktop top-up store (game credits, mobile load, gift cards) built with **Python OOP**, **SQLite**, and **PyQt6**.
Create, read, update and delete orders; every order is saved in a local SQLite database.

## Run it

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows   (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
python main.py
```

The database file `topup.db` is created automatically on first run and filled from `catalog.py`.

## Run the tests

```bash
python -m unittest -v
```

## Project structure

| File | Purpose |
|---|---|
| `main.py` | Starts the app |
| `gui.py` | PyQt6 window (controls, signals/slots, message boxes) |
| `models.py` | Classes: `Product` + subclasses, `Order` |
| `database.py` | SQLite schema, transactions, CRUD |
| `catalog.py` | Seed product data |
| `tests/` | Automated tests |
| `docs/` | Exam 3 technical documentation |

## Documentation

See [`docs/Exam3_Technical_Documentation.md`](docs/Exam3_Technical_Documentation.md).
