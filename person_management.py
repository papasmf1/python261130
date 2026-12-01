"""사람과 일하는 사람들의 정보를 기억하고 보여 주는 이야기예요.

클래스는 사람을 만들 때 쓰는 도장 같은 것이에요.
도장으로 만든 사람 하나하나를 객체라고 불러요.
self는 지금 이야기하고 있는 바로 그 사람을 뜻해요.
"""

class Person:
    """사람 한 명의 번호와 이름을 기억하는 도장이에요.

    id는 사람을 구별하는 번호이고, name은 그 사람의 이름이에요.
    """

    def __init__(self, id, name):
        """새 사람을 만들 때 번호와 이름을 알려 줘요.

        __init__은 새 사람이 만들어질 때 저절로 불려요.
        받은 id와 name을 이 사람의 주머니에 넣듯이 기억해요.
        예를 들어 Person(1, "민수")라고 만들 수 있어요.
        """
        self.id = id
        self.name = name

    def printInfo(self):
        """이 사람의 번호와 이름을 화면에 보여 줘요.

        print는 화면에 글자를 보여 줘요.
        글자 앞의 f와 중괄호 {}는 기억해 둔 값을 글자에 넣어 줘요.
        """
        print(f"ID: {self.id}, Name: {self.name}")


class Manager(Person):
    """사람의 정보에 직책까지 기억하는 관리자 도장이에요.

    Person을 물려받아서 번호와 이름도 가질 수 있어요.
    title에는 팀장처럼 어떤 직책인지 적어요.
    """

    def __init__(self, id, name, title):
        """새 관리자의 번호, 이름, 직책을 기억해요.

        super().__init__(id, name)은 Person에게 번호와 이름을
        기억해 달라고 부탁해요. 그리고 여기에서 직책도 기억해요.
        예를 들어 Manager(2, "지수", "팀장")이라고 만들 수 있어요.
        """
        super().__init__(id, name)
        self.title = title

    def printInfo(self):
        """관리자의 번호, 이름, 직책을 화면에 보여 줘요.

        Person의 printInfo와 이름은 같지만, 직책도 함께 보여 줘요.
        """
        print(f"ID: {self.id}, Name: {self.name}, Title: {self.title}")


class Employee(Person):
    """사람의 정보에 할 수 있는 기술까지 기억하는 직원 도장이에요.

    Person을 물려받아서 번호와 이름도 가질 수 있어요.
    skill에는 이 직원이 할 수 있는 일을 적어요.
    """

    def __init__(self, id, name, skill):
        """새 직원의 번호, 이름, 기술을 기억해요.

        super().__init__(id, name)은 Person에게 번호와 이름을
        기억해 달라고 부탁해요. 그리고 여기에서 기술도 기억해요.
        예를 들어 Employee(3, "수진", "그림 그리기")라고 만들 수 있어요.
        """
        super().__init__(id, name)
        self.skill = skill

    def printInfo(self):
        """직원의 번호, 이름, 기술을 화면에 보여 줘요.

        Person의 printInfo와 이름은 같지만, 기술도 함께 보여 줘요.
        """
        print(f"ID: {self.id}, Name: {self.name}, Skill: {self.skill}")


#인스턴스 생성
person1 = Person(1, "민수")
manager1 = Manager(2, "지수", "팀장")
employee1 = Employee(3, "수진", "그림 그리기")

person1.printInfo()
manager1.printInfo()
employee1.printInfo()