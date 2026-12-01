# 클래스연습.py 

#1)클래스 정의
class Person:
    #초기화 메서드
    def __init__(self):
        self.name = "default name"
    def printInfo(self):
        print(f"My name is {self.name}")

#2)인스턴스 생성 
p1 = Person()
p1.name = "전우치"
p2 = Person()

#3)메서드 호출
p1.printInfo()
p2.printInfo()
    