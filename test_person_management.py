import io
import unittest
from contextlib import redirect_stdout

from person_management import Employee, Manager, Person


class PersonManagementTests(unittest.TestCase):
    def output_of(self, person):
        output = io.StringIO()
        with redirect_stdout(output):
            person.printInfo()
        return output.getvalue()

    def test_person_attributes(self):
        person = Person(1, "Alice")
        self.assertEqual((person.id, person.name), (1, "Alice"))

    def test_person_print_info(self):
        self.assertEqual(self.output_of(Person(1, "Alice")), "ID: 1, Name: Alice\n")

    def test_manager_attributes(self):
        manager = Manager(2, "Bob", "Director")
        self.assertEqual((manager.id, manager.name, manager.title), (2, "Bob", "Director"))

    def test_manager_print_info(self):
        self.assertEqual(
            self.output_of(Manager(2, "Bob", "Director")),
            "ID: 2, Name: Bob, Title: Director\n",
        )

    def test_employee_attributes(self):
        employee = Employee(3, "Carol", "Python")
        self.assertEqual((employee.id, employee.name, employee.skill), (3, "Carol", "Python"))

    def test_employee_print_info(self):
        self.assertEqual(
            self.output_of(Employee(3, "Carol", "Python")),
            "ID: 3, Name: Carol, Skill: Python\n",
        )

    def test_subclasses_are_people(self):
        self.assertIsInstance(Manager(2, "Bob", "Director"), Person)
        self.assertIsInstance(Employee(3, "Carol", "Python"), Person)

    def test_polymorphic_print_info(self):
        people = [Person(1, "A"), Manager(2, "B", "Lead"), Employee(3, "C", "Python")]
        self.assertEqual(
            [self.output_of(person) for person in people],
            [
                "ID: 1, Name: A\n",
                "ID: 2, Name: B, Title: Lead\n",
                "ID: 3, Name: C, Skill: Python\n",
            ],
        )

    def test_updated_attributes_are_printed(self):
        manager = Manager(1, "Alice", "Lead")
        manager.name = "Bob"
        manager.title = "Director"
        self.assertEqual(self.output_of(manager), "ID: 1, Name: Bob, Title: Director\n")

    def test_korean_text_and_string_id(self):
        employee = Employee("001", "홍길동", "개발")
        self.assertEqual(self.output_of(employee), "ID: 001, Name: 홍길동, Skill: 개발\n")


if __name__ == "__main__":
    unittest.main()
