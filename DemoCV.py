import base64
import logging
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI
from PyQt6.QtCore import QThread, Qt, pyqtSignal
from PyQt6.QtGui import QCloseEvent, QImageReader, QPixmap
from PyQt6.QtWidgets import (
    QApplication,
    QFileDialog,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)


class AnalysisWorker(QThread):
    result_ready = pyqtSignal(str)
    error_occurred = pyqtSignal(str)

    def __init__(self, image_path, image_format, api_key):
        super().__init__()
        self.image_path = image_path
        self.image_format = image_format
        self.api_key = api_key

    def run(self):
        try:
            image_data = base64.b64encode(Path(self.image_path).read_bytes()).decode("ascii")
            client = OpenAI(api_key=self.api_key, timeout=60.0, max_retries=0)
            response = client.responses.create(
                model="gpt-4o-mini",
                input=[{
                    "role": "user",
                    "content": [
                        {
                            "type": "input_text",
                            "text": "이 사진의 내용을 자세히 분석하여 한국어로 설명해 주세요.",
                        },
                        {
                            "type": "input_image",
                            "image_url": f"data:image/{self.image_format};base64,{image_data}",
                        },
                    ],
                }],
            )
            if not response.output_text:
                raise ValueError("분석 결과가 비어 있습니다.")
            self.result_ready.emit(response.output_text)
        except Exception as exc:
            logging.exception("이미지 분석에 실패했습니다.")
            self.error_occurred.emit(str(exc))


class Form(QMainWindow):
    def __init__(self):
        super().__init__()
        self.image_path = None
        self.image_format = None
        self.worker = None
        self.setWindowTitle("사진 내용 분석")
        self.resize(700, 700)

        container = QWidget()
        layout = QVBoxLayout(container)
        self.image_label = QLabel("사진을 선택하세요.")
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_label.setMinimumHeight(250)
        layout.addWidget(self.image_label)

        self.select_button = QPushButton("사진 선택")
        self.select_button.clicked.connect(self.select_image)
        layout.addWidget(self.select_button)

        self.analyze_button = QPushButton("사진 분석")
        self.analyze_button.setEnabled(False)
        self.analyze_button.clicked.connect(self.analyze_image)
        layout.addWidget(self.analyze_button)

        self.result = QTextEdit()
        self.result.setReadOnly(True)
        self.result.setPlaceholderText("사진 분석 결과가 여기에 표시됩니다.")
        layout.addWidget(self.result)
        self.setCentralWidget(container)

    def select_image(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "사진 선택", "", "이미지 파일 (*.png *.jpg *.jpeg *.webp)"
        )
        if not path:
            return

        reader = QImageReader(path)
        image_format = bytes(reader.format()).decode("ascii").lower()
        image = reader.read()
        if image.isNull() or image_format not in {"png", "jpeg", "webp"}:
            QMessageBox.warning(self, "사진 선택 오류", "PNG, JPEG 또는 WebP 이미지를 선택하세요.")
            return

        self.image_path = path
        self.image_format = image_format
        pixmap = QPixmap.fromImage(image)
        self.image_label.setPixmap(pixmap.scaled(
            600, 300, Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        ))
        self.result.clear()
        self.analyze_button.setEnabled(True)

    def analyze_image(self):
        load_dotenv(Path(__file__).resolve().with_name(".env"))
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key or not api_key.strip():
            QMessageBox.warning(self, "API 키 오류", ".env에 OPENAI_API_KEY를 설정하세요.")
            return

        self.select_button.setEnabled(False)
        self.analyze_button.setEnabled(False)
        self.result.setPlainText("사진을 분석하고 있습니다...")
        self.worker = AnalysisWorker(self.image_path, self.image_format, api_key)
        self.worker.result_ready.connect(self.result.setPlainText)
        self.worker.error_occurred.connect(self.show_error)
        self.worker.finished.connect(self.analysis_finished)
        self.worker.start()

    def show_error(self, message):
        self.result.clear()
        QMessageBox.critical(self, "분석 오류", f"사진을 분석하지 못했습니다.\n{message}")

    def analysis_finished(self):
        self.select_button.setEnabled(True)
        self.analyze_button.setEnabled(True)

    def closeEvent(self, event: QCloseEvent):
        if self.worker is not None and self.worker.isRunning():
            QMessageBox.information(self, "분석 진행 중", "분석이 끝난 후 창을 닫아 주세요.")
            event.ignore()
            return
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = Form()
    window.show()
    sys.exit(app.exec())
