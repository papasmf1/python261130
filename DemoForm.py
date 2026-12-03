
# DemoForm.py
# DemoForm.ui(화면단) + DemoForm.py(로직단)
import sys 
from PyQt6.QtWidgets import QApplication, QDialog
from PyQt6 import uic 

#미리 준비한 화면을 로딩 
form_class = uic.loadUiType("DemoForm.ui")[0] 

# DemoForm 클래스 정의
class DemoForm(QDialog, form_class):
    #초기화 메서드 정의
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.label.setText("첫번째 PyQt화면을 출력")

#직접 이 모듈을 실행한 경우라면
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = DemoForm()
    window.show()
    sys.exit(app.exec())
