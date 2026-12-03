
# DemoForm2.py
# DemoForm2.ui(화면단) + DemoForm2.py(로직단)
import sys 
#사용하는 클래스명을 선언 
from PyQt6.QtWidgets import QApplication, QMainWindow
from PyQt6 import uic 

#미리 준비한 화면을 로딩(새로운 파일로 변경) 
form_class = uic.loadUiType("DemoForm2.ui")[0] 

# DemoForm 클래스 정의
class DemoForm2(QMainWindow, form_class):
    #초기화 메서드 정의
    def __init__(self):
        super().__init__()
        self.setupUi(self)
    #슬롯메서드를 추가
    def firstClick(self):
        self.label.setText("첫번째 버튼을 클릭함")
    def secondClick(self):
        self.label.setText("두번째 버튼을 클릭했습니다!")
    def thirdClick(self):
        self.label.setText("세번째 버튼을 클릭했습니다!")


#직접 이 모듈을 실행한 경우라면
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = DemoForm2()
    window.show()
    sys.exit(app.exec())
