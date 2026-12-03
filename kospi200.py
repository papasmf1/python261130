"""네이버 증권의 코스피 시가총액 상위 200개 종목을 화면에 표시합니다.

실행 전에 pip install beautifulsoup4 selenium PyQt6 openpyxl을 실행하고 Chrome을 설치하세요.
엑셀로 저장 버튼을 누르면 프로그램과 같은 폴더의 NaverStock.xlsx에 저장합니다.
우선주가 포함될 수 있으며, 공식 코스피 200 지수 구성종목과는 다릅니다.
시가총액 순위는 API 기준이며, 표와 API의 시세 수집 시점은 다를 수 있습니다.
거래대금과 시가총액은 원 단위이며, 표는 조/억/만, API는 숫자로 표시합니다.
"""

import json
import os
import re
import sys
import tempfile
import traceback
from decimal import Decimal, InvalidOperation
from pathlib import Path
from urllib.parse import urlencode, urljoin
from urllib.request import Request, urlopen

from bs4 import BeautifulSoup
from PyQt6.QtCore import QThread, pyqtSignal
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QFrame,
    QHeaderView,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.chrome.webdriver import WebDriver as Chrome
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait


PAGE_URL = "https://stock.naver.com/market/stock/kr"
RANKING_PATH = "/market/stock/kr/stocklist/capitalization"
API_PATH = "/api/domestic/market/stock/default"
HEADERS = {"User-Agent": "Mozilla/5.0", "Referer": PAGE_URL}
STOCK_COUNT = 200
PAGE_SIZE = 1000
def output_path():
    program_path = Path(sys.executable) if getattr(sys, "frozen", False) else Path(__file__)
    return program_path.resolve().with_name("NaverStock.xlsx")


OUTPUT_FILE = output_path()
HEADINGS = (
    "순위", "종목코드", "종목명", "현재가(원)", "전일대비(원)", "등락률(%)",
    "거래량(주)", "거래대금", "고가(원)", "저가(원)", "시가총액", "출처",
)

STYLE = """
    QWidget#root { background: #0c1424; color: #e8f1fa; font-family: "Malgun Gothic"; font-size: 13px; }
    QFrame#hero { background: #192f4c; border: 1px solid #315576; border-radius: 12px; }
    QLabel#eyebrow { color: #5de2c2; font-size: 11px; font-weight: bold; }
    QLabel#title { color: #f5fbff; font-size: 23px; font-weight: bold; }
    QLabel#hint { color: #a9bfd5; font-size: 12px; }
    QLabel#status { color: #c3d6e7; font-weight: bold; }
    QPushButton { background: #47d9bb; color: #092e32; border: none; border-radius: 7px;
                  padding: 10px 24px; font-weight: bold; }
    QPushButton:hover { background: #78ebd2; }
    QPushButton:pressed { background: #24b99c; }
    QPushButton:disabled { background: #334e5c; color: #9ab0bb; }
    QPushButton#saveButton { background: #315a7c; color: #e8f4fa; }
    QPushButton#saveButton:hover { background: #40779d; }
    QPushButton#saveButton:disabled { background: #293b4b; color: #8498a7; }
    QTableWidget { background: #101f32; alternate-background-color: #152840;
                   color: #edf5fd; gridline-color: #29415a; border: 1px solid #31506b;
                   border-radius: 8px; selection-background-color: #176f79; }
    QTableWidget::item { padding: 5px; }
    QHeaderView::section { background: #243f5b; color: #cce4f2; border: none;
                           border-bottom: 1px solid #42627c; padding: 8px; font-weight: bold; }
    QTableCornerButton::section { background: #243f5b; border: none; }
    QProgressBar { background: #14283b; border: none; border-radius: 3px; height: 6px; }
    QProgressBar::chunk { background: #47d9bb; border-radius: 3px; }
"""


def fetch(url):
    request = Request(url, headers=HEADERS)
    with urlopen(request, timeout=15) as response:
        return response.read()


def fetch_api_stocks():
    params = {
        "tradeType": "KRX",
        "marketType": "KOSPI",
        "orderType": "marketSum",
        "startIdx": 0,
        "pageSize": PAGE_SIZE,
    }
    stocks = []
    while True:
        api_url = urljoin(PAGE_URL, API_PATH) + "?" + urlencode(params)
        page_stocks = json.loads(fetch(api_url))
        if not isinstance(page_stocks, list):
            raise ValueError("종목 목록의 형식이 예상과 다릅니다.")
        stocks.extend(page_stocks)
        if len(page_stocks) < PAGE_SIZE:
            break
        params["startIdx"] += 1

    fields = ("itemcode", "itemname", "nowPrice", "prevChangePrice",
              "prevChangeRate", "tradeVolume", "tradeAmount", "highPrice",
              "lowPrice", "marketSum")
    if len(stocks) < STOCK_COUNT:
        raise ValueError("코스피 종목 200개를 가져오지 못했습니다.")
    if any(not isinstance(stock, dict) or any(stock.get(field) is None for field in fields)
           for stock in stocks):
        raise ValueError("종목 정보의 형식이 예상과 다릅니다.")
    if len({stock["itemcode"] for stock in stocks}) != len(stocks):
        raise ValueError("중복 종목이 포함되어 있습니다. 다시 실행해 주세요.")
    try:
        stocks.sort(key=lambda stock: Decimal(stock["marketSum"]), reverse=True)
    except (InvalidOperation, TypeError):
        raise ValueError("시가총액을 숫자로 해석하지 못했습니다.") from None
    return stocks


def parse_table(html):
    soup = BeautifulSoup(html, "html.parser")
    table = next(
        (table for table in soup.select("table")
         if table.caption and "주식 테이블" in table.caption.get_text()),
        None,
    )
    if table is None:
        raise ValueError("종목 표를 찾지 못했습니다. 페이지 구조가 변경되었을 수 있습니다.")

    stocks = {}
    for row in table.select("tbody tr"):
        cells = row.find_all("td", recursive=False)
        if len(cells) != 9:
            raise ValueError("종목 표의 열 구성이 예상과 다릅니다.")
        link = cells[1].select_one('a[href^="/domestic/stock/"]')
        name = cells[1].select_one('span[class$="_text"]')
        prices = [cells[index].select_one('span[class$="_price"]') for index in (2, 4, 6, 7)]
        amount = cells[3].select_one('span[class$="_amount"]')
        rate = cells[3].select_one('span[class*="_module-percent"]')
        if not link or not name or not all(prices) or not amount or not rate:
            raise ValueError("종목 표에서 필요한 정보를 찾지 못했습니다.")
        match = re.match(r"^/domestic/stock/([^/]+)/price", link["href"])
        if not match:
            raise ValueError("종목 코드 링크의 형식이 예상과 다릅니다.")
        code = match.group(1)
        if code in stocks:
            raise ValueError("종목 표에 중복 종목이 포함되어 있습니다.")
        rate_text = rate.get_text(strip=True).strip("()%")
        for hidden in amount.select(".a11y"):
            hidden.decompose()
        change = amount.get_text(strip=True)
        if rate_text.startswith("-") and not change.startswith("-"):
            change = "-" + change
        stocks[code] = {
            "itemcode": code,
            "itemname": name.get_text(strip=True),
            "nowPrice": prices[0].get_text(strip=True),
            "prevChangePrice": change,
            "prevChangeRate": rate_text,
            "tradeVolume": prices[1].get_text(strip=True),
            "tradeAmount": cells[5].get_text(" ", strip=True),
            "highPrice": prices[2].get_text(strip=True),
            "lowPrice": prices[3].get_text(strip=True),
            "marketSum": cells[8].get_text(" ", strip=True),
        }
    return stocks


def fetch_table_stocks(api_stocks):
    options = ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument("--window-size=1280,900")
    driver = Chrome(options=options)
    try:
        driver.set_page_load_timeout(30)
        driver.get(urljoin(PAGE_URL, RANKING_PATH))
        wait = WebDriverWait(driver, 30)
        button = wait.until(
            lambda browser: next(
                (item for item in browser.find_elements(By.CSS_SELECTOR, 'button[role="radio"]')
                 if item.text == "코스피"),
                False,
            )
        )
        button.click()
        codes = {stock["itemcode"] for stock in api_stocks}

        def loaded(browser):
            if button.get_attribute("aria-checked") != "true":
                return False
            soup = BeautifulSoup(browser.page_source, "html.parser")
            links = soup.select('table tbody tr td:nth-of-type(2) a[href^="/domestic/stock/"]')
            found = {link["href"].split("/")[3] for link in links}
            return len(found) >= 100 and found <= codes

        wait.until(loaded)
        stocks = parse_table(driver.page_source)
        if len(stocks) < 100:
            raise ValueError("종목 표를 충분히 불러오지 못했습니다.")
        return stocks
    finally:
        driver.quit()


def collect_stocks():
    api_stocks = fetch_api_stocks()
    table_stocks = fetch_table_stocks(api_stocks)
    result = []
    for stock in api_stocks[:STOCK_COUNT]:
        code = stock["itemcode"]
        if code in table_stocks:
            result.append((table_stocks[code], "표"))
        else:
            result.append((stock, "API"))
    return result


def stock_values(rank, stock, source):
    return (
        rank, stock["itemcode"], stock["itemname"], stock["nowPrice"],
        stock["prevChangePrice"], stock["prevChangeRate"], stock["tradeVolume"],
        stock["tradeAmount"], stock["highPrice"], stock["lowPrice"],
        stock["marketSum"], source,
    )


def save_stocks(stocks, output_file):
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "코스피 종목"
    sheet.append(HEADINGS)
    for cell in sheet[1]:
        cell.font = Font(name="맑은 고딕", bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="243F5B")
        cell.alignment = Alignment(horizontal="center")
    for rank, (stock, source) in enumerate(stocks, 1):
        sheet.append(stock_values(rank, stock, source))
        for cell in sheet[sheet.max_row]:
            if isinstance(cell.value, str):
                cell.data_type = "s"
            cell.font = Font(name="맑은 고딕", color="203549")
            if rank % 2 == 0:
                cell.fill = PatternFill("solid", fgColor="EAF3F7")
    sheet.freeze_panes = "C2"
    sheet.auto_filter.ref = sheet.dimensions
    sheet.row_dimensions[1].height = 25
    for index, width in enumerate((10, 14, 24, 16, 16, 14, 16, 22, 16, 16, 24, 10), 1):
        sheet.column_dimensions[get_column_letter(index)].width = width

    temporary_path = None
    try:
        with tempfile.NamedTemporaryFile(
            prefix=".NaverStock-", suffix=".xlsx", dir=output_file.parent, delete=False
        ) as temporary:
            temporary_path = Path(temporary.name)
        workbook.save(temporary_path)
        os.replace(temporary_path, output_file)
    finally:
        workbook.close()
        if temporary_path is not None and temporary_path.exists():
            temporary_path.unlink()


class StockWorker(QThread):
    collected = pyqtSignal(object)
    failed = pyqtSignal(str)

    def run(self):
        try:
            stocks = collect_stocks()
        except Exception as error:
            traceback.print_exc()
            self.failed.emit(f"{type(error).__name__}: {error}")
        else:
            self.collected.emit(stocks)


class SaveWorker(QThread):
    saved = pyqtSignal(str)
    failed = pyqtSignal(str)

    def __init__(self, stocks, output_file):
        super().__init__()
        self.stocks = stocks
        self.output_file = output_file

    def run(self):
        try:
            save_stocks(self.stocks, self.output_file)
        except Exception as error:
            traceback.print_exc()
            self.failed.emit(f"{type(error).__name__}: {error}")
        else:
            self.saved.emit(str(self.output_file))


class StockWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.worker = None
        self.stocks = []
        self.closing = False
        self.setWindowTitle("코스피 종목 수집")
        self.resize(1050, 700)
        self.setMinimumSize(720, 500)

        container = QWidget()
        container.setObjectName("root")
        container.setStyleSheet(STYLE)
        layout = QVBoxLayout(container)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)
        hero = QFrame()
        hero.setObjectName("hero")
        hero_layout = QVBoxLayout(hero)
        hero_layout.setContentsMargins(20, 16, 20, 16)
        eyebrow = QLabel("NAVER STOCK  /  KOSPI")
        eyebrow.setObjectName("eyebrow")
        hero_layout.addWidget(eyebrow)
        title = QLabel("코스피 시가총액 상위 200개 종목")
        title.setObjectName("title")
        hero_layout.addWidget(title)
        description = QLabel(
            "공식 코스피 200 지수 구성종목과 다를 수 있습니다. "
            "시가총액 순위는 API 기준이며 표와 API의 수집 시점은 다를 수 있습니다."
        )
        description.setObjectName("hint")
        description.setWordWrap(True)
        hero_layout.addWidget(description)
        layout.addWidget(hero)
        hint = QLabel(
            "거래대금과 시가총액은 원 단위입니다. 표 출처는 조/억/만, API 출처는 숫자로 표시합니다."
        )
        hint.setObjectName("hint")
        hint.setWordWrap(True)
        layout.addWidget(hint)

        controls = QHBoxLayout()
        self.collect_button = QPushButton("종목 수집")
        self.collect_button.clicked.connect(self.start_collection)
        controls.addWidget(self.collect_button)
        self.save_button = QPushButton("엑셀로 저장")
        self.save_button.setObjectName("saveButton")
        self.save_button.setEnabled(False)
        self.save_button.clicked.connect(self.start_save)
        controls.addWidget(self.save_button)
        self.status_label = QLabel("종목 수집 버튼을 눌러 주세요.")
        self.status_label.setObjectName("status")
        self.status_label.setWordWrap(True)
        controls.addWidget(self.status_label, 1)
        layout.addLayout(controls)
        self.progress = QProgressBar()
        self.progress.setRange(0, 0)
        self.progress.hide()
        layout.addWidget(self.progress)

        self.table = QTableWidget(0, len(HEADINGS))
        self.table.setHorizontalHeaderLabels(HEADINGS)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Interactive)
        self.table.setColumnWidth(0, 90)
        layout.addWidget(self.table)
        self.setCentralWidget(container)

    def start_collection(self):
        if self.worker is not None:
            return
        self.collect_button.setEnabled(False)
        self.save_button.setEnabled(False)
        self.progress.show()
        self.status_label.setText("종목 정보를 수집하고 있습니다...")
        self.worker = StockWorker()
        self.worker.collected.connect(self.show_stocks)
        self.worker.failed.connect(self.show_error)
        self.worker.finished.connect(self.operation_finished)
        self.worker.start()

    def start_save(self):
        if self.worker is not None or not self.stocks:
            return
        if OUTPUT_FILE.exists() and QMessageBox.question(
            self, "엑셀 파일 덮어쓰기",
            f"{OUTPUT_FILE.name} 파일이 이미 있습니다. 덮어쓰시겠습니까?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        ) != QMessageBox.StandardButton.Yes:
            return
        self.collect_button.setEnabled(False)
        self.save_button.setEnabled(False)
        self.progress.show()
        self.status_label.setText("엑셀 파일을 저장하고 있습니다...")
        self.worker = SaveWorker(self.stocks, OUTPUT_FILE)
        self.worker.saved.connect(self.show_saved)
        self.worker.failed.connect(self.show_save_error)
        self.worker.finished.connect(self.operation_finished)
        self.worker.start()

    def show_stocks(self, stocks):
        self.stocks = stocks
        self.table.setRowCount(len(stocks))
        for row, (stock, source) in enumerate(stocks):
            for column, value in enumerate(stock_values(row + 1, stock, source)):
                self.table.setItem(row, column, QTableWidgetItem(str(value)))
        self.status_label.setText(f"{len(stocks)}개 종목을 수집했습니다. 엑셀로 저장할 수 있습니다.")

    def show_saved(self, path):
        self.status_label.setText(f"{self.table.rowCount()}개 종목 엑셀 저장 완료: {path}")

    def show_save_error(self, message):
        self.status_label.setText("종목은 수집했지만 엑셀 저장에 실패했습니다.")
        if not self.closing:
            QMessageBox.critical(self, "엑셀 저장 실패", message)

    def show_error(self, message):
        self.status_label.setText("종목 수집에 실패했습니다.")
        if not self.closing:
            QMessageBox.critical(self, "종목 수집 실패", message)

    def operation_finished(self):
        self.progress.hide()
        self.worker.deleteLater()
        self.worker = None
        if self.closing:
            self.close()
        else:
            self.collect_button.setEnabled(True)
            self.save_button.setEnabled(bool(self.stocks))

    def closeEvent(self, event):
        if self.worker is not None:
            self.closing = True
            self.collect_button.setEnabled(False)
            self.save_button.setEnabled(False)
            self.status_label.setText("작업이 끝나면 창을 닫습니다...")
            event.ignore()
        else:
            event.accept()


def main():
    app = QApplication(sys.argv)
    window = StockWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
