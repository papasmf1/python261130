import sqlite3
import sys
from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)


def database_path():
    program_path = Path(sys.executable) if getattr(sys, "frozen", False) else Path(__file__)
    return program_path.resolve().with_name("bicycle_products.db")


DATABASE_PATH = database_path()
MAX_PRICE = 9223372036854775807

STYLE = """
    QWidget#root {
        background-color: #0b1220;
        color: #e8f0fa;
        font-family: "Malgun Gothic", "Segoe UI", sans-serif;
        font-size: 13px;
    }
    QFrame#hero {
        background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                    stop:0 #165d75, stop:0.55 #214783, stop:1 #643b86);
        border: 1px solid #477fa0;
        border-radius: 16px;
    }
    QLabel#eyebrow {
        color: #75f3d4;
        font-size: 11px;
        font-weight: bold;
        letter-spacing: 2px;
    }
    QLabel#title {
        color: #ffffff;
        font-size: 25px;
        font-weight: bold;
    }
    QLabel#subtitle, QLabel#hint {
        color: #afc4db;
        font-size: 12px;
    }
    QFrame#card {
        background-color: #152238;
        border: 1px solid #293d59;
        border-radius: 14px;
    }
    QLabel#sectionTitle {
        color: #f3f8ff;
        font-size: 16px;
        font-weight: bold;
    }
    QLabel {
        color: #c3d3e6;
        font-weight: bold;
    }
    QLineEdit {
        background-color: #0d192b;
        color: #f4f8ff;
        border: 1px solid #344d6a;
        border-radius: 7px;
        padding: 8px 10px;
        selection-background-color: #20bda5;
    }
    QLineEdit:focus {
        border: 1px solid #42e2c1;
    }
    QLineEdit:read-only {
        background-color: #1d3046;
        color: #a7bdd3;
    }
    QPushButton {
        color: #ffffff;
        background-color: #375579;
        border: 1px solid #4d719a;
        border-radius: 7px;
        padding: 9px 18px;
        font-weight: bold;
    }
    QPushButton:hover { background-color: #4a6f99; }
    QPushButton:pressed { background-color: #253f60; }
    QPushButton#addButton {
        color: #072b2b;
        background-color: #47e5bf;
        border-color: #68f5d2;
    }
    QPushButton#addButton:hover { background-color: #81f4d8; }
    QPushButton#addButton:pressed { background-color: #27bc9b; }
    QPushButton#deleteButton {
        color: #ffd3d6;
        background-color: #563043;
        border-color: #985069;
    }
    QPushButton#deleteButton:hover { background-color: #784055; }
    QPushButton#deleteButton:pressed { background-color: #452333; }
    QTableWidget {
        background-color: #0d192b;
        alternate-background-color: #13243a;
        color: #e8f0fa;
        gridline-color: #283c55;
        border: 1px solid #344d6a;
        border-radius: 7px;
        selection-background-color: #176f79;
        selection-color: #ffffff;
    }
    QTableWidget::item { padding: 5px; }
    QHeaderView::section {
        background-color: #233b57;
        color: #c7e2f0;
        border: none;
        border-bottom: 1px solid #42617e;
        padding: 8px;
        font-weight: bold;
    }
    QTableCornerButton::section {
        background-color: #233b57;
        border: none;
    }
"""


class ProductWindow(QMainWindow):
    def __init__(self, database_path=DATABASE_PATH):
        super().__init__()
        self.connection = sqlite3.connect(database_path)
        try:
            with self.connection:
                self.connection.execute(
                    """CREATE TABLE IF NOT EXISTS MyProduct (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL,
                        price INTEGER NOT NULL CHECK (price >= 0)
                    )"""
                )
        except sqlite3.Error:
            self.connection.close()
            raise

        self.setWindowTitle("자전거용품 관리")
        self.resize(780, 760)
        self.setMinimumSize(600, 650)

        hero = QFrame()
        hero.setObjectName("hero")
        hero_layout = QVBoxLayout(hero)
        hero_layout.setContentsMargins(24, 18, 24, 20)
        hero_layout.setSpacing(4)
        eyebrow = QLabel("RIDE  /  GEAR  /  MANAGE")
        eyebrow.setObjectName("eyebrow")
        title = QLabel("자전거용품 관리")
        title.setObjectName("title")
        subtitle = QLabel("라이딩에 필요한 모든 용품을 한곳에서 관리하세요.")
        subtitle.setObjectName("subtitle")
        hero_layout.addWidget(eyebrow)
        hero_layout.addWidget(title)
        hero_layout.addWidget(subtitle)

        self.id_input = QLineEdit()
        self.id_input.setReadOnly(True)
        self.id_input.setPlaceholderText("자동 생성")
        self.name_input = QLineEdit()
        self.price_input = QLineEdit()
        self.price_input.setPlaceholderText("0 이상의 정수")

        form = QFormLayout()
        form.setSpacing(10)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        form.addRow("상품 ID", self.id_input)
        form.addRow("상품명", self.name_input)
        form.addRow("가격", self.price_input)

        buttons = QHBoxLayout()
        buttons.setSpacing(10)
        for label, object_name, callback in (
            ("입력", "addButton", self.add_product),
            ("수정", "editButton", self.update_product),
            ("삭제", "deleteButton", self.delete_product),
        ):
            button = QPushButton(label)
            button.setObjectName(object_name)
            button.clicked.connect(callback)
            buttons.addWidget(button)

        form_card = QFrame()
        form_card.setObjectName("card")
        form_layout = QVBoxLayout(form_card)
        form_layout.setContentsMargins(20, 16, 20, 18)
        form_layout.setSpacing(12)
        form_title = QLabel("상품 정보")
        form_title.setObjectName("sectionTitle")
        form_layout.addWidget(form_title)
        form_layout.addLayout(form)
        form_layout.addLayout(buttons)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("상품명 검색 (빈칸: 전체)")
        search_button = QPushButton("검색")
        search_button.clicked.connect(self.refresh_products)
        self.search_input.returnPressed.connect(self.refresh_products)
        search = QHBoxLayout()
        search.addWidget(self.search_input)
        search.addWidget(search_button)

        self.table = QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels(["ID", "상품명", "가격"])
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(38)
        self.table.horizontalHeader().setSectionResizeMode(
            1, QHeaderView.ResizeMode.Stretch
        )
        self.table.cellClicked.connect(self.select_product)

        list_card = QFrame()
        list_card.setObjectName("card")
        list_layout = QVBoxLayout(list_card)
        list_layout.setContentsMargins(20, 16, 20, 20)
        list_layout.setSpacing(12)
        list_title = QLabel("상품 목록")
        list_title.setObjectName("sectionTitle")
        hint = QLabel("행을 선택하여 상품을 수정하거나 삭제할 수 있습니다.")
        hint.setObjectName("hint")
        list_layout.addWidget(list_title)
        list_layout.addWidget(hint)
        list_layout.addLayout(search)
        list_layout.addWidget(self.table)

        container = QWidget()
        container.setObjectName("root")
        container.setStyleSheet(STYLE)
        layout = QVBoxLayout(container)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)
        layout.addWidget(hero)
        layout.addWidget(form_card)
        layout.addWidget(list_card, 1)
        self.setCentralWidget(container)
        self.refresh_products()
        self.name_input.setFocus()

    def product_values(self):
        name = self.name_input.text().strip()
        price_text = self.price_input.text().strip()
        if not name:
            QMessageBox.warning(self, "입력 오류", "상품명을 입력하세요.")
            return None
        if not price_text.isascii() or not price_text.isdecimal():
            QMessageBox.warning(self, "입력 오류", "가격은 0 이상의 정수로 입력하세요.")
            return None
        # Avoid converting arbitrarily large strings and exceeding SQLite's integer range.
        digits = price_text.lstrip("0") or "0"
        if len(digits) > len(str(MAX_PRICE)) or int(digits) > MAX_PRICE:
            QMessageBox.warning(self, "입력 오류", "가격이 허용 범위를 초과했습니다.")
            return None
        return name, int(digits)

    def selected_id(self):
        value = self.id_input.text()
        if not value:
            QMessageBox.warning(self, "선택 오류", "목록에서 상품을 선택하세요.")
            return None
        return int(value)

    def clear_form(self):
        self.id_input.clear()
        self.name_input.clear()
        self.price_input.clear()
        self.table.clearSelection()

    def add_product(self):
        values = self.product_values()
        if values is None:
            return
        try:
            with self.connection:
                self.connection.execute(
                    "INSERT INTO MyProduct (name, price) VALUES (?, ?)", values
                )
        except sqlite3.Error as error:
            QMessageBox.critical(self, "데이터베이스 오류", str(error))
            return
        self.clear_form()
        self.refresh_products()

    def update_product(self):
        product_id = self.selected_id()
        if product_id is None:
            return
        values = self.product_values()
        if values is None:
            return
        try:
            with self.connection:
                cursor = self.connection.execute(
                    "UPDATE MyProduct SET name = ?, price = ? WHERE id = ?",
                    (*values, product_id),
                )
        except sqlite3.Error as error:
            QMessageBox.critical(self, "데이터베이스 오류", str(error))
            return
        if cursor.rowcount == 0:
            QMessageBox.warning(self, "수정 오류", "선택한 상품이 존재하지 않습니다.")
        self.clear_form()
        self.refresh_products()

    def delete_product(self):
        product_id = self.selected_id()
        if product_id is None:
            return
        if QMessageBox.question(self, "삭제 확인", "선택한 상품을 삭제하시겠습니까?") != QMessageBox.StandardButton.Yes:
            return
        try:
            with self.connection:
                cursor = self.connection.execute(
                    "DELETE FROM MyProduct WHERE id = ?", (product_id,)
                )
        except sqlite3.Error as error:
            QMessageBox.critical(self, "데이터베이스 오류", str(error))
            return
        if cursor.rowcount == 0:
            QMessageBox.warning(self, "삭제 오류", "선택한 상품이 존재하지 않습니다.")
        self.clear_form()
        self.refresh_products()

    def refresh_products(self):
        try:
            rows = self.connection.execute(
                "SELECT id, name, price FROM MyProduct WHERE instr(name, ?) > 0 ORDER BY id",
                (self.search_input.text().strip(),),
            ).fetchall()
        except sqlite3.Error as error:
            QMessageBox.critical(self, "데이터베이스 오류", str(error))
            return
        self.clear_form()
        self.table.setRowCount(len(rows))
        for row_number, row in enumerate(rows):
            for column, value in enumerate(row):
                item = QTableWidgetItem(str(value))
                if column != 1:
                    item.setTextAlignment(
                        Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
                    )
                self.table.setItem(row_number, column, item)

    def select_product(self, row, column):
        self.id_input.setText(self.table.item(row, 0).text())
        self.name_input.setText(self.table.item(row, 1).text())
        self.price_input.setText(self.table.item(row, 2).text())

    def closeEvent(self, event):
        self.connection.close()
        super().closeEvent(event)


def main():
    app = QApplication(sys.argv)
    try:
        window = ProductWindow()
    except sqlite3.Error as error:
        QMessageBox.critical(None, "데이터베이스 오류", str(error))
        return 1
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
