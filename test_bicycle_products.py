import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ["QT_QPA_PLATFORM"] = "offscreen"

from PyQt6.QtWidgets import QApplication, QMessageBox, QPushButton

from bicycle_products import ProductWindow, database_path


class ProductWindowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.window = ProductWindow(":memory:")

    def tearDown(self):
        self.window.close()

    def add(self, name, price):
        self.window.name_input.setText(name)
        self.window.price_input.setText(price)
        self.window.add_product()

    def test_database_path_for_packaged_executable(self):
        executable = str(Path(tempfile.gettempdir()) / "BikeApp" / "BikeApp.exe")
        with patch("sys.executable", executable), patch("sys.frozen", True, create=True):
            self.assertEqual(
                database_path(), Path(executable).resolve().with_name("bicycle_products.db")
            )

    def test_crud_and_automatic_ids(self):
        self.add("헬멧", "12000")
        self.add("장갑", "3000")
        self.assertEqual(self.window.table.rowCount(), 2)
        self.window.select_product(0, 0)
        self.window.name_input.setText("자전거 헬멧")
        self.window.price_input.setText("15000")
        self.window.update_product()
        self.assertEqual(self.window.table.item(0, 1).text(), "자전거 헬멧")
        self.assertEqual(self.window.table.item(0, 2).text(), "15000")
        self.window.select_product(1, 0)
        with patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.Yes):
            self.window.delete_product()
        self.add("라이트", "0")
        rows = self.window.connection.execute(
            "SELECT id, name, price FROM MyProduct ORDER BY id"
        ).fetchall()
        self.assertEqual(rows, [(1, "자전거 헬멧", 15000), (3, "라이트", 0)])

    def test_search_is_literal_and_empty_shows_all(self):
        self.add("헬멧 100%", "1")
        self.add("헬멧 일반", "2")
        self.window.search_input.setText("%")
        self.window.refresh_products()
        self.assertEqual(self.window.table.rowCount(), 1)
        self.assertEqual(self.window.table.item(0, 1).text(), "헬멧 100%")
        self.window.search_input.clear()
        self.window.refresh_products()
        self.assertEqual(self.window.table.rowCount(), 2)

    def test_invalid_input_and_missing_selection(self):
        with patch.object(QMessageBox, "warning") as warning:
            self.add(" ", "10")
            self.add("헬멧", "-1")
            self.add("헬멧", "9223372036854775808")
            self.window.update_product()
            self.window.delete_product()
        self.assertEqual(warning.call_count, 5)
        self.assertEqual(self.window.table.rowCount(), 0)

    def test_more_than_200_rows_and_filtered_updates(self):
        with self.window.connection:
            self.window.connection.executemany(
                "INSERT INTO MyProduct (name, price) VALUES (?, ?)",
                [(f"상품 {i}", i) for i in range(205)],
            )
        self.window.refresh_products()
        self.assertEqual(self.window.table.rowCount(), 205)
        self.window.search_input.setText("상품 204")
        self.window.refresh_products()
        self.window.select_product(0, 0)
        self.window.name_input.setText("변경됨")
        self.window.update_product()
        self.assertEqual(self.window.table.rowCount(), 0)

    def test_buttons_and_persistence(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "products.db"
            window = ProductWindow(path)
            buttons = {button.text(): button for button in window.findChildren(QPushButton)}
            window.name_input.setText("자전거 벨")
            window.price_input.setText("9000")
            buttons["입력"].click()
            window.search_input.setText("벨")
            buttons["검색"].click()
            self.assertEqual(window.table.rowCount(), 1)
            window.table.cellClicked.emit(0, 0)
            window.price_input.setText("9500")
            buttons["수정"].click()
            window.close()

            reopened = ProductWindow(path)
            try:
                self.assertEqual(reopened.table.item(0, 1).text(), "자전거 벨")
                self.assertEqual(reopened.table.item(0, 2).text(), "9500")
                reopened.table.cellClicked.emit(0, 0)
                delete = next(
                    button for button in reopened.findChildren(QPushButton)
                    if button.text() == "삭제"
                )
                with patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.Yes):
                    delete.click()
                self.assertEqual(reopened.table.rowCount(), 0)
            finally:
                reopened.close()


if __name__ == "__main__":
    unittest.main()
