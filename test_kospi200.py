import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from openpyxl import load_workbook
from PyQt6.QtCore import QEventLoop, QTimer
from PyQt6.QtWidgets import QApplication, QMessageBox

import kospi200


def sample_stocks():
    return [({
        "itemcode": "005930",
        "itemname": "=test",
        "nowPrice": "200,000",
        "prevChangePrice": "-2,000",
        "prevChangeRate": "-1.0",
        "tradeVolume": "1,000",
        "tradeAmount": "3조 500억",
        "highPrice": "202,000",
        "lowPrice": "198,000",
        "marketSum": "1178000000000000",
    }, "표")]


class StockWindowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])
        cls.app.setQuitOnLastWindowClosed(False)

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.output = Path(self.directory.name) / "NaverStock.xlsx"
        self.output_patch = patch.object(kospi200, "OUTPUT_FILE", self.output)
        self.output_patch.start()
        self.window = kospi200.StockWindow()

    def tearDown(self):
        self.window.close()
        self.output_patch.stop()
        self.directory.cleanup()

    def wait_for_worker(self):
        loop = QEventLoop()
        timer = QTimer()
        timer.setSingleShot(True)
        timer.timeout.connect(loop.quit)
        self.window.worker.finished.connect(loop.quit)
        timer.start(10000)
        loop.exec()
        self.app.processEvents()
        self.assertIsNone(self.window.worker, "수집 작업이 끝나지 않았습니다.")

    def collect_sample(self):
        with patch.object(kospi200, "collect_stocks", return_value=sample_stocks()):
            self.window.start_collection()
            self.wait_for_worker()

    def test_collection_then_button_saves_matching_excel_data(self):
        self.assertFalse(self.window.save_button.isEnabled())
        self.collect_sample()
        self.assertEqual(self.window.width(), 1050)
        self.assertEqual(self.window.table.columnWidth(0), 90)
        self.assertTrue(self.window.collect_button.isEnabled())
        self.assertTrue(self.window.save_button.isEnabled())
        self.assertEqual(self.window.table.rowCount(), 1)
        self.assertFalse(self.output.exists())
        self.window.save_button.click()
        self.wait_for_worker()
        self.assertIn("저장 완료", self.window.status_label.text())
        workbook = load_workbook(self.output)
        try:
            sheet = workbook.active
            self.assertEqual(sheet.max_row, 2)
            self.assertEqual(tuple(cell.value for cell in sheet[1]), kospi200.HEADINGS)
            self.assertEqual(sheet["B2"].value, "005930")
            self.assertEqual(sheet["C2"].value, "=test")
            self.assertEqual(sheet["C2"].data_type, "s")
            self.assertEqual(sheet["K2"].value, "1178000000000000")
            self.assertEqual(sheet["K2"].value, self.window.table.item(0, 10).text())
        finally:
            workbook.close()

    def test_existing_file_requires_confirmation(self):
        self.output.write_bytes(b"existing")
        self.collect_sample()
        with patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.No):
            self.window.save_button.click()
        self.assertIsNone(self.window.worker)
        self.assertEqual(self.output.read_bytes(), b"existing")

    def test_save_failure_keeps_results_and_reports_error(self):
        self.collect_sample()
        with patch.object(kospi200, "save_stocks", side_effect=PermissionError("locked")), \
             patch.object(QMessageBox, "critical") as alert:
            self.window.save_button.click()
            self.wait_for_worker()
        self.assertEqual(self.window.table.rowCount(), 1)
        self.assertIn("저장에 실패", self.window.status_label.text())
        self.assertIn("locked", alert.call_args.args[2])
        self.assertTrue(self.window.collect_button.isEnabled())

    def test_packaged_output_is_next_to_executable(self):
        executable = str(Path(self.directory.name) / "StockApp.exe")
        with patch.object(kospi200.sys, "executable", executable), \
             patch.object(kospi200.sys, "frozen", True, create=True):
            self.assertEqual(kospi200.output_path(), self.output)


if __name__ == "__main__":
    unittest.main()
