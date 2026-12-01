
#부모 클래스 정의 
class Person:
    def __init__(self, name, phoneNumber):
        self.name = name
        self.phoneNumber = phoneNumber
    def printInfo(self):
        print("Info(Name:{0}, Phone Number: {1})".format(self.name, self.phoneNumber))

#자식 클래스 정의 
class Student(Person):
    #상속받고 재정의(override)
    def __init__(self, name, phoneNumber, subject, studentID):
        super().__init__(name, phoneNumber)
        self.subject = subject
        self.studentID = studentID
    #자식 클래스에서 재정의(override)
    def printInfo(self):
        print(
        "Info(Name:{0}, Phone Number: {1}, Subject: {2}, Student ID: {3})".format(
            self.name, self.phoneNumber, self.subject, self.studentID))

#인스턴스 생성 
p = Person("전우치", "010-222-1234")
s = Student("이순신", "010-111-1234", "컴공", "261234")
p.printInfo()
s.printInfo()


