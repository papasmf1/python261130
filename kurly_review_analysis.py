"""컬리 상품 후기 300개를 수집하고 간단한 키워드 기반 감성 통계를 표시합니다.

설치: python -m pip install requests beautifulsoup4 pandas matplotlib PyQt6
실행: python kurly_review_analysis.py

후기는 컬리 페이지에서 사용하는 API를 통해 최신순으로 가져옵니다.
키워드 방식은 문맥, 부정 표현과 반어를 정확히 이해하지 못합니다.
사이트 정책이나 API가 변경되면 수집이 중단될 수 있습니다.
"""

import sys
import time

import pandas as pd
import requests
from bs4 import BeautifulSoup
from matplotlib import font_manager
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from PyQt6.QtCore import QThread, pyqtSignal
from PyQt6.QtWidgets import (
    QApplication,
    QHeaderView,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)


PRODUCT_URL = "https://www.kurly.com/goods/5114853?collectionCode=2611-winterfood"
REVIEW_URL = "https://api.kurly.com/product-review/v4/contents-products/5114853/reviews"
LIMIT = 300
LABELS = ["긍정", "부정", "혼합", "판단불가"]
POSITIVE = ("맛있", "맛나요", "맛나", "좋아요", "좋아", "만족", "추천", "재구매", "편리", "편해", "푸짐", "신선", "부드럽", "괜찮")
NEGATIVE = ("맛없", "맛이 없", "별로", "실망", "불만", "아쉽", "아쉬", "부족", "비싸", "짜요", "짰", "싱거", "냄새", "질겨", "퍽퍽", "불편", "못 먹", "안 좋아")


def classify_review(text):
    """키워드가 함께 있으면 혼합, 모두 없으면 판단불가로 분류합니다."""
    positive = any(word in text.replace("안 좋아", "") for word in POSITIVE)
    negative = any(word in text for word in NEGATIVE)
    if positive and negative:
        return "혼합"
    if positive:
        return "긍정"
    if negative:
        return "부정"
    return "판단불가"


def collect_reviews(session, limit=LIMIT, progress=None):
    response = session.get(PRODUCT_URL, timeout=20)
    response.raise_for_status()
    soup = BeautifulSoup(response.content, "html.parser")
    title_tag = soup.select_one('meta[property="og:title"]')
    title = title_tag.get("content", "").strip() if title_tag else ""
    if not title:
        raise ValueError("상품 페이지에서 상품명을 찾지 못했습니다.")

    reviews = []
    seen_ids = set()
    seen_cursors = set()
    after = None
    while len(reviews) < limit:
        params = {"sortType": "RECENTLY", "size": 10, "onlyImage": "false"}
        if after is not None:
            params["after"] = after
        response = session.get(REVIEW_URL, params=params, timeout=20)
        response.raise_for_status()
        payload = response.json()
        if not isinstance(payload, dict) or payload.get("success") is not True:
            raise ValueError("후기 API가 성공 응답을 반환하지 않았습니다.")
        data = payload.get("data")
        if not isinstance(data, dict) or not isinstance(data.get("reviews"), list):
            raise ValueError("후기 API 응답 형식이 변경되었습니다.")
        for item in data["reviews"]:
            if not isinstance(item, dict) or "no" not in item or not isinstance(item.get("contents"), str):
                raise ValueError("후기 데이터 형식이 변경되었습니다.")
            if item["no"] in seen_ids:
                continue
            seen_ids.add(item["no"])
            text = BeautifulSoup(item["contents"], "html.parser").get_text(" ", strip=True)
            if not text:
                continue
            reviews.append({"번호": item["no"], "작성일": item.get("registeredAt", ""), "후기": text})
            if len(reviews) == limit:
                break
        if progress:
            progress(len(reviews), limit)
        if len(reviews) >= limit:
            break
        cursor = data.get("nextCursor")
        if cursor is None:
            break
        if not isinstance(cursor, dict):
            raise ValueError("후기 페이지 커서 형식이 변경되었습니다.")
        after = cursor.get("after")
        if not after:
            break
        if after in seen_cursors:
            raise ValueError("후기 페이지 커서가 반복되어 수집을 중단했습니다.")
        seen_cursors.add(after)
        time.sleep(0.2)
    if not reviews:
        raise ValueError("수집한 후기가 없습니다.")
    return title, pd.DataFrame(reviews)


def analyze_reviews(reviews):
    result = reviews.copy()
    result["분류"] = result["후기"].map(classify_review)
    counts = result["분류"].value_counts().reindex(LABELS, fill_value=0)
    stats = pd.DataFrame({"건수": counts, "비율(%)": counts / len(result) * 100})
    return result, stats


class ReviewWorker(QThread):
    progress = pyqtSignal(int, int)
    completed = pyqtSignal(str, object, object)
    failed = pyqtSignal(str)

    def run(self):
        try:
            with requests.Session() as session:
                session.headers.update({"User-Agent": "Mozilla/5.0", "Referer": PRODUCT_URL})
                title, reviews = collect_reviews(session, progress=self.progress.emit)
            analyzed, stats = analyze_reviews(reviews)
            self.completed.emit(title, analyzed, stats)
        except Exception as exc:
            self.failed.emit(f"{type(exc).__name__}: {exc}")


class ReviewWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("컬리 상품 후기 감성 분석")
        self.resize(1100, 800)
        self.worker = None

        font_names = {font.name for font in font_manager.fontManager.ttflist}
        korean_font = next((name for name in ("Malgun Gothic", "AppleGothic", "NanumGothic") if name in font_names), None)
        self.figure = Figure(figsize=(7, 3), tight_layout=True)
        self.korean_font = korean_font
        self.canvas = FigureCanvasQTAgg(self.figure)
        self.status = QLabel("버튼을 눌러 최신 후기 최대 300개를 분석하세요.")
        self.info = QLabel("키워드 기반 추정: 긍정·부정 단어가 모두 있으면 혼합, 없으면 판단불가입니다.")
        self.info.setWordWrap(True)
        self.button = QPushButton("후기 수집 및 분석")
        self.button.clicked.connect(self.start_analysis)
        self.table = QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels(["작성일", "분류", "후기"])
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout = QVBoxLayout()
        for widget in (self.button, self.status, self.info, self.canvas, self.table):
            layout.addWidget(widget)
        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

    def start_analysis(self):
        self.button.setEnabled(False)
        self.status.setText("상품 정보와 후기를 가져오는 중...")
        self.worker = ReviewWorker(self)
        self.worker.progress.connect(lambda count, total: self.status.setText(f"후기 수집 중: {count}/{total}건"))
        self.worker.completed.connect(self.show_results)
        self.worker.failed.connect(self.show_error)
        self.worker.finished.connect(lambda: self.button.setEnabled(True))
        self.worker.start()

    def show_results(self, title, reviews, stats):
        total = len(reviews)
        partial = " (300건 미만: 더 이상 수집할 후기가 없습니다)" if total < LIMIT else ""
        summary = " / ".join(f"{label} {int(stats.loc[label, '건수'])}건 ({stats.loc[label, '비율(%)']:.1f}%)" for label in LABELS)
        self.status.setText(f"{title} | 총 {total}건{partial}\n{summary}")
        self.table.setRowCount(total)
        for row, (_, review) in enumerate(reviews.iterrows()):
            for col, field in enumerate(("작성일", "분류", "후기")):
                self.table.setItem(row, col, QTableWidgetItem(str(review[field])))

        self.figure.clear()
        axes = self.figure.add_subplot(111)
        bars = axes.bar(LABELS, stats["건수"].tolist(), color=["#4caf50", "#f44336", "#ff9800", "#9e9e9e"])
        axes.set_ylabel("후기 수", fontname=self.korean_font)
        axes.set_title("후기 감성 분류 (키워드 기반)", fontname=self.korean_font)
        for tick in axes.get_xticklabels() + axes.get_yticklabels():
            if self.korean_font:
                tick.set_fontname(self.korean_font)
        axes.bar_label(bars)
        axes.set_ylim(0, max(1, int(stats["건수"].max()) * 1.15))
        self.canvas.draw()

    def show_error(self, message):
        self.status.setText("수집 또는 분석에 실패했습니다.")
        QMessageBox.critical(self, "오류", message)

    def closeEvent(self, event):
        if self.worker and self.worker.isRunning():
            QMessageBox.information(self, "수집 중", "수집이 끝난 뒤 창을 닫아 주세요.")
            event.ignore()
        else:
            event.accept()


def main():
    app = QApplication(sys.argv)
    window = ReviewWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
