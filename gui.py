"""gui.py - PyQt6 window. Talks only to Database/models, never writes SQL itself."""
import sqlite3

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QAbstractItemView, QComboBox, QHBoxLayout, QLabel, QLineEdit, QListWidget,
    QMainWindow, QMessageBox, QPushButton, QTableWidget, QTableWidgetItem,
    QVBoxLayout, QWidget,
)

COLUMNS = ["ID", "Category", "Item", "Price", "Account", "Date"]


class MainWindow(QMainWindow):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.products = []              # products shown in the list widget
        self.setWindowTitle("Buseng Top-Up")
        self.resize(720, 680)
        self._build_ui()
        self._connect_signals()
        self.refresh_items()
        self.refresh_table()

    # ---------- layout ----------

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        layout.addWidget(QLabel("Category"))
        self.category = QComboBox()
        self.category.addItems(self.db.get_categories())
        layout.addWidget(self.category)

        layout.addWidget(QLabel("Amount"))
        self.item_list = QListWidget()
        self.item_list.setMaximumHeight(130)
        layout.addWidget(self.item_list)

        self.account_label = QLabel()
        layout.addWidget(self.account_label)
        self.account = QLineEdit()
        layout.addWidget(self.account)

        self.total_label = QLabel()
        layout.addWidget(self.total_label)

        row = QHBoxLayout()
        self.add_btn = QPushButton("Add order")
        self.update_btn = QPushButton("Update selected")
        self.delete_btn = QPushButton("Delete selected")
        self.clear_btn = QPushButton("Clear form")
        for button in (self.add_btn, self.update_btn, self.delete_btn, self.clear_btn):
            row.addWidget(button)
        layout.addLayout(row)

        layout.addWidget(QLabel("Orders (click a row to edit or delete it)"))
        self.table = QTableWidget(0, len(COLUMNS))
        self.table.setHorizontalHeaderLabels(COLUMNS)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.verticalHeader().setVisible(False)
        layout.addWidget(self.table, stretch=1)

        self.summary_label = QLabel()
        layout.addWidget(self.summary_label)

    def _connect_signals(self):
        """signal -> slot wiring (event handling)."""
        self.category.currentTextChanged.connect(self.refresh_items)
        self.item_list.currentRowChanged.connect(self.update_total)
        self.add_btn.clicked.connect(self.add_order)
        self.update_btn.clicked.connect(self.update_order)
        self.delete_btn.clicked.connect(self.delete_order)
        self.clear_btn.clicked.connect(self.clear_form)
        self.table.itemSelectionChanged.connect(self.on_row_select)

    # ---------- form helpers ----------

    def refresh_items(self, *_):
        self.products = self.db.get_products(self.category.currentText())
        self.item_list.clear()
        for product in self.products:
            self.item_list.addItem(str(product))
        if self.products:
            self.account_label.setText(self.products[0].account_label)
        self.total_label.setText("Select an amount to see the total.")

    def selected_product(self):
        row = self.item_list.currentRow()
        return self.products[row] if 0 <= row < len(self.products) else None

    def update_total(self, *_):
        product = self.selected_product()
        if product:
            self.total_label.setText(
                f"Total: P{product.price}   (you save P{product.savings})")

    def selected_order_id(self):
        rows = self.table.selectionModel().selectedRows()
        if not rows:
            return None
        return int(self.table.item(rows[0].row(), 0).text())

    def clear_form(self):
        self.account.clear()
        self.item_list.setCurrentRow(-1)
        self.item_list.clearSelection()
        self.table.clearSelection()
        self.total_label.setText("Select an amount to see the total.")

    def _product_id_or_zero(self):
        product = self.selected_product()
        return product.id if product else 0

    # ---------- READ ----------

    def refresh_table(self):
        orders = self.db.get_orders()
        self.table.setRowCount(len(orders))
        for r, order in enumerate(orders):
            values = [order.id, order.product.category, order.product.name,
                      f"P{order.price_paid}", order.account, order.created_at]
            for c, value in enumerate(values):
                self.table.setItem(r, c, QTableWidgetItem(str(value)))
        self.summary_label.setText(
            f"Orders: {self.db.order_count()}   Total sales: P{self.db.total_sales()}")

    def on_row_select(self):
        order_id = self.selected_order_id()
        if order_id is None:
            return
        order = self.db.get_order(order_id)
        self.category.setCurrentText(order.product.category)   # triggers refresh_items
        for row, product in enumerate(self.products):
            if product.id == order.product.id:
                self.item_list.setCurrentRow(row)
                break
        self.account.setText(order.account)

    # ---------- CREATE / UPDATE / DELETE ----------

    def add_order(self):
        try:
            self.db.create_order(self._product_id_or_zero(), self.account.text())
        except ValueError as error:                      # validation problem
            QMessageBox.warning(self, "Cannot add order", str(error))
            return
        except sqlite3.Error as error:                   # database problem
            QMessageBox.critical(self, "Database error", str(error))
            return
        self.refresh_table()
        self.clear_form()
        QMessageBox.information(self, "Order added",
                                "Order saved. (Demo only: no payment taken.)")

    def update_order(self):
        order_id = self.selected_order_id()
        if order_id is None:
            QMessageBox.warning(self, "Nothing selected", "Click an order in the table first.")
            return
        try:
            self.db.update_order(order_id, self._product_id_or_zero(), self.account.text())
        except ValueError as error:
            QMessageBox.warning(self, "Cannot update order", str(error))
            return
        except sqlite3.Error as error:
            QMessageBox.critical(self, "Database error", str(error))
            return
        self.refresh_table()
        QMessageBox.information(self, "Order updated", f"Order {order_id} updated.")

    def delete_order(self):
        order_id = self.selected_order_id()
        if order_id is None:
            QMessageBox.warning(self, "Nothing selected", "Click an order in the table first.")
            return
        answer = QMessageBox.question(self, "Delete order", f"Delete order {order_id}?")
        if answer != QMessageBox.StandardButton.Yes:
            return
        try:
            self.db.delete_order(order_id)
        except sqlite3.Error as error:
            QMessageBox.critical(self, "Database error", str(error))
            return
        self.refresh_table()
        self.clear_form()
