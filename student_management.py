"""
Student Management System
-------------------------
A console-based Python 3 application to manage student academic records.
Demonstrates Object-Oriented Programming (Classes, Objects, Encapsulation,
Inheritance, Abstraction), JSON file handling, and exception handling.
"""

from abc import ABC, abstractmethod
import json
import os


# ==============================================================================
# Custom Exception Classes
# ==============================================================================

class InvalidStudentDataError(ValueError):
    """Raised when student details (ID, name, department, year, or marks) are invalid."""
    pass


class DuplicateStudentError(Exception):
    """Raised when attempting to add a student with an ID that already exists."""
    pass


class StudentNotFoundError(Exception):
    """Raised when a requested student record cannot be found."""
    pass


# ==============================================================================
# Abstract Base Class: Person (Demonstrates Abstraction & Encapsulation)
# ==============================================================================

class Person(ABC):
    """Abstract base class representing a person in the academic system."""

    def __init__(self, name):
        """Initialize a Person with a validated name."""
        self.__name = ""
        self.name = name  # Uses setter for validation

    @property
    def name(self):
        """Return the person's name."""
        return self.__name

    @name.setter
    def name(self, value):
        """Validate and set the person's name."""
        if not isinstance(value, str) or not value.strip():
            raise InvalidStudentDataError("Name cannot be empty.")
        cleaned_name = value.strip()
        # Allow letters, spaces, dots, and hyphens in names
        if not all(ch.isalpha() or ch in (" ", ".", "-") for ch in cleaned_name):
            raise InvalidStudentDataError(
                "Name must contain only letters, spaces, dots, or hyphens."
            )
        self.__name = cleaned_name

    @abstractmethod
    def display_details(self):
        """Display formatted details of the person (must be implemented by subclasses)."""
        pass

    @abstractmethod
    def to_dict(self):
        """Convert object data into a JSON-serializable dictionary."""
        pass


# ==============================================================================
# Derived Class: Student (Demonstrates Inheritance, Encapsulation & Polymorphism)
# ==============================================================================

class Student(Person):
    """Represents a student record, inheriting common attributes from Person."""

    VALID_YEARS = (1, 2, 3, 4)
    SUBJECTS = ("Python", "Java", "DSA")

    def __init__(self, student_id, name, department, year, python_marks, java_marks, dsa_marks):
        """Initialize a Student object with validated personal and academic details."""
        super().__init__(name)  # Call parent class (Person) constructor

        self.__student_id = ""
        self.__department = ""
        self.__year = 1
        self.__marks = {}

        # Set attributes through validated property setters
        self.student_id = student_id
        self.department = department
        self.year = year
        self.set_marks(python_marks, java_marks, dsa_marks)

    # --- Encapsulated Properties (Getters and Setters) ---

    @property
    def student_id(self):
        """Return the unique student ID."""
        return self.__student_id

    @staticmethod
    def validate_student_id(value):
        """Validate and normalize a student ID (alphanumeric, hyphens, underscores allowed)."""
        if not isinstance(value, str) or not value.strip():
            raise InvalidStudentDataError("Student ID cannot be empty.")
        cleaned_id = value.strip()
        if not all(ch.isalnum() or ch in ("-", "_") for ch in cleaned_id):
            raise InvalidStudentDataError(
                "Invalid Student ID. Use only letters, numbers, '-' or '_' (no spaces)."
            )
        return cleaned_id

    @student_id.setter
    def student_id(self, value):
        """Validate and set the student ID."""
        self.__student_id = self.validate_student_id(value)

    @property
    def department(self):
        """Return the student's department."""
        return self.__department

    @department.setter
    def department(self, value):
        """Validate and set the student's department."""
        if not isinstance(value, str) or not value.strip():
            raise InvalidStudentDataError("Department cannot be empty.")
        cleaned_dept = value.strip()
        if not all(ch.isalpha() or ch in (" ", "&", "-") for ch in cleaned_dept):
            raise InvalidStudentDataError(
                "Department must contain valid text characters (e.g., CSE, IT, ECE)."
            )
        self.__department = cleaned_dept

    @property
    def year(self):
        """Return the student's academic year (1-4)."""
        return self.__year

    @year.setter
    def year(self, value):
        """Validate and set the academic year (must be an integer between 1 and 4)."""
        if isinstance(value, bool):
            raise InvalidStudentDataError("Year must be an integer between 1 and 4.")
        try:
            year_int = int(value)
        except (TypeError, ValueError) as exc:
            raise InvalidStudentDataError("Year must be a valid integer (1 to 4).") from exc

        if year_int not in self.VALID_YEARS:
            raise InvalidStudentDataError("Invalid year. Year must be between 1 and 4.")
        self.__year = year_int

    @property
    def python_marks(self):
        """Return marks scored in Python."""
        return self.__marks["Python"]

    @python_marks.setter
    def python_marks(self, value):
        """Validate and set Python marks."""
        self.__marks["Python"] = self._validate_mark(value, "Python")

    @property
    def java_marks(self):
        """Return marks scored in Java."""
        return self.__marks["Java"]

    @java_marks.setter
    def java_marks(self, value):
        """Validate and set Java marks."""
        self.__marks["Java"] = self._validate_mark(value, "Java")

    @property
    def dsa_marks(self):
        """Return marks scored in DSA."""
        return self.__marks["DSA"]

    @dsa_marks.setter
    def dsa_marks(self, value):
        """Validate and set DSA marks."""
        self.__marks["DSA"] = self._validate_mark(value, "DSA")

    @property
    def marks(self):
        """Return a copy of the subject marks dictionary to preserve encapsulation."""
        return dict(self.__marks)

    @staticmethod
    def _validate_mark(value, subject_name):
        """Validate that a subject mark is numeric and within 0 to 100."""
        if isinstance(value, bool):
            raise InvalidStudentDataError(f"{subject_name} marks must be a number.")
        try:
            mark = float(value)
        except (TypeError, ValueError) as exc:
            raise InvalidStudentDataError(
                f"Invalid {subject_name} marks: must be a numeric value."
            ) from exc

        if not (0 <= mark <= 100):
            raise InvalidStudentDataError(
                f"Invalid {subject_name} marks ({mark}): must be between 0 and 100."
            )
        return round(mark, 2)

    def set_marks(self, python_marks, java_marks, dsa_marks):
        """Validate and update all three subject marks together."""
        validated_python = self._validate_mark(python_marks, "Python")
        validated_java = self._validate_mark(java_marks, "Java")
        validated_dsa = self._validate_mark(dsa_marks, "DSA")
        self.__marks = {
            "Python": validated_python,
            "Java": validated_java,
            "DSA": validated_dsa,
        }

    # --- Academic Calculations ---

    def calculate_total(self):
        """Calculate and return the total marks across all subjects."""
        return round(sum(self.__marks.values()), 2)

    def calculate_average(self):
        """Calculate and return the average marks across all subjects."""
        return round(sum(self.__marks.values()) / len(self.SUBJECTS), 2)

    def get_grade(self):
        """Return the letter grade based on the student's average marks."""
        avg = self.calculate_average()
        if avg >= 90:
            return "A+"
        if avg >= 80:
            return "A"
        if avg >= 70:
            return "B"
        if avg >= 60:
            return "C"
        if avg >= 50:
            return "D"
        return "F"

    # --- Implementation of Abstract Methods ---

    def display_details(self):
        """Print a formatted summary of the student's details."""
        print("-" * 55)
        print(f"Student ID   : {self.student_id}")
        print(f"Name         : {self.name}")
        print(f"Department   : {self.department}")
        print(f"Year         : {self.year}")
        print(f"Python Marks : {self.python_marks}")
        print(f"Java Marks   : {self.java_marks}")
        print(f"DSA Marks    : {self.dsa_marks}")
        print(f"Total Marks  : {self.calculate_total()} / 300")
        print(f"Average Marks: {self.calculate_average():.2f} (Grade: {self.get_grade()})")
        print("-" * 55)

    def to_dict(self):
        """Convert the Student object into a dictionary for JSON storage."""
        return {
            "student_id": self.student_id,
            "name": self.name,
            "department": self.department,
            "year": self.year,
            "python_marks": self.python_marks,
            "java_marks": self.java_marks,
            "dsa_marks": self.dsa_marks,
        }

    @classmethod
    def from_dict(cls, data):
        """Create a Student object from a dictionary loaded from JSON."""
        required_keys = (
            "student_id",
            "name",
            "department",
            "year",
            "python_marks",
            "java_marks",
            "dsa_marks",
        )
        for key in required_keys:
            if key not in data:
                raise InvalidStudentDataError(f"Missing field '{key}' in stored record.")

        return cls(
            student_id=data["student_id"],
            name=data["name"],
            department=data["department"],
            year=data["year"],
            python_marks=data["python_marks"],
            java_marks=data["java_marks"],
            dsa_marks=data["dsa_marks"],
        )


# ==============================================================================
# Manager Class: StudentManager (Demonstrates Encapsulation & Abstraction)
# ==============================================================================

class StudentManager:
    """
    Manages the collection of Student objects and handles persistent storage.
    Provides high-level operations while hiding internal list and JSON details.
    """

    def __init__(self, file_path=None):
        """Initialize the manager and automatically load existing records."""
        if file_path is None:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            file_path = os.path.join(base_dir, "students.json")

        self.__file_path = file_path
        self.__students = []
        self.__load_records()

    # --- Private Helper Methods (Internal Implementation Details) ---

    def __load_records(self):
        """Load student records from the JSON file on startup."""
        try:
            with open(self.__file_path, "r", encoding="utf-8") as file:
                content = file.read().strip()
                if not content:
                    # Handle empty JSON file gracefully
                    self.__students = []
                    return

                raw_data = json.loads(content)
                if not isinstance(raw_data, list):
                    raise ValueError("JSON root must be a list of student records.")

                loaded_students = []
                seen_ids = set()
                for record in raw_data:
                    student = Student.from_dict(record)
                    normalized_id = student.student_id.lower()
                    if normalized_id not in seen_ids:
                        seen_ids.add(normalized_id)
                        loaded_students.append(student)
                self.__students = loaded_students

        except FileNotFoundError:
            # Data file does not exist yet; start with an empty list
            self.__students = []
        except (json.JSONDecodeError, InvalidStudentDataError, ValueError) as exc:
            print(f"[Warning] Could not parse '{self.__file_path}': {exc}")
            print("[Warning] Starting with an empty student list.")
            self.__students = []
        except OSError as exc:
            print(f"[Error] Unable to read '{self.__file_path}': {exc}")
            self.__students = []

    def __save_records(self):
        """Save all current student records to the JSON file."""
        directory = os.path.dirname(os.path.abspath(self.__file_path))
        if directory and not os.path.exists(directory):
            os.makedirs(directory, exist_ok=True)

        data_to_save = [student.to_dict() for student in self.__students]
        with open(self.__file_path, "w", encoding="utf-8") as file:
            json.dump(data_to_save, file, indent=4)

    def __find_student(self, student_id):
        """Find and return a Student object by ID (case-insensitive), or None."""
        if not isinstance(student_id, str) or not student_id.strip():
            raise InvalidStudentDataError("Student ID cannot be empty.")
        target_id = student_id.strip().lower()
        for student in self.__students:
            if student.student_id.lower() == target_id:
                return student
        return None

    # --- Public Abstracted Operations ---

    def student_exists(self, student_id):
        """Return True if a student with the given ID already exists."""
        return self.__find_student(student_id) is not None

    def add_student(self, student):
        """Add a new Student record after checking for duplicate IDs, then save."""
        if not isinstance(student, Student):
            raise TypeError("Expected a Student object.")

        if self.__find_student(student.student_id) is not None:
            raise DuplicateStudentError(
                f"A student with ID '{student.student_id}' already exists."
            )

        self.__students.append(student)
        try:
            self.__save_records()
        except OSError:
            self.__students.pop()
            raise

    def get_all_students(self):
        """Return a shallow copy of all student records."""
        return list(self.__students)

    def display_all_students(self):
        """Display all stored student records in a clean table format."""
        if not self.__students:
            print("\nNo student records found.")
            return

        print("\n" + "=" * 92)
        print(
            f"{'ID':<10} {'Name':<18} {'Dept':<10} {'Year':<6} "
            f"{'Python':<8} {'Java':<8} {'DSA':<8} {'Avg':<8} {'Grade':<5}"
        )
        print("=" * 92)
        for s in self.__students:
            print(
                f"{s.student_id:<10} {s.name:<18} {s.department:<10} {s.year:<6} "
                f"{s.python_marks:<8.2f} {s.java_marks:<8.2f} {s.dsa_marks:<8.2f} "
                f"{s.calculate_average():<8.2f} {s.get_grade():<5}"
            )
        print("=" * 92)
        print(f"Total Students: {len(self.__students)}")

    def search_student(self, student_id):
        """Search for a student by ID and return the Student object."""
        student = self.__find_student(student_id)
        if student is None:
            raise StudentNotFoundError(f"Student with ID '{student_id.strip()}' not found.")
        return student

    def update_student(
        self,
        student_id,
        name=None,
        department=None,
        year=None,
        python_marks=None,
        java_marks=None,
        dsa_marks=None,
    ):
        """Update existing student fields (ignoring None values) and save to JSON."""
        student = self.search_student(student_id)

        # Save previous state in case validation fails mid-update
        old_data = student.to_dict()
        try:
            if name is not None:
                student.name = name
            if department is not None:
                student.department = department
            if year is not None:
                student.year = year
            if python_marks is not None:
                student.python_marks = python_marks
            if java_marks is not None:
                student.java_marks = java_marks
            if dsa_marks is not None:
                student.dsa_marks = dsa_marks
            self.__save_records()
        except (InvalidStudentDataError, OSError):
            # Roll back to previous valid values if validation or disk save fails
            student.name = old_data["name"]
            student.department = old_data["department"]
            student.year = old_data["year"]
            student.set_marks(
                old_data["python_marks"],
                old_data["java_marks"],
                old_data["dsa_marks"],
            )
            raise

        return student

    def delete_student(self, student_id):
        """Delete a student record by ID and save the updated list."""
        student = self.search_student(student_id)
        index = self.__students.index(student)
        self.__students.pop(index)
        try:
            self.__save_records()
        except OSError:
            self.__students.insert(index, student)
            raise
        return student

    def calculate_student_average(self, student_id):
        """Return the average marks for a specific student."""
        student = self.search_student(student_id)
        return student.calculate_average()

    def calculate_class_average(self):
        """Return the overall average marks across all students."""
        if not self.__students:
            return 0.0
        total_avg = sum(student.calculate_average() for student in self.__students)
        return round(total_avg / len(self.__students), 2)


# ==============================================================================
# Console Application Helpers and Main Menu Loop
# ==============================================================================

def prompt_for_new_student(manager):
    """Collect input from the user and add a new student record."""
    print("\n--- Add New Student ---")
    try:
        student_id = Student.validate_student_id(
            input("Enter Student ID (e.g., S101): ")
        )
        if manager.student_exists(student_id):
            raise DuplicateStudentError(
                f"A student with ID '{student_id}' already exists."
            )

        name = input("Enter Name: ")
        department = input("Enter Department (e.g., CSE): ")
        year = input("Enter Year (1-4): ")
        python_marks = input("Enter Python Marks (0-100): ")
        java_marks = input("Enter Java Marks (0-100): ")
        dsa_marks = input("Enter DSA Marks (0-100): ")

        new_student = Student(
            student_id=student_id,
            name=name,
            department=department,
            year=year,
            python_marks=python_marks,
            java_marks=java_marks,
            dsa_marks=dsa_marks,
        )
        manager.add_student(new_student)
        print(f"\n[Success] Student '{new_student.name}' (ID: {new_student.student_id}) added and saved!")
    except (InvalidStudentDataError, DuplicateStudentError, OSError) as exc:
        print(f"\n[Error] {exc}")


def prompt_for_search(manager):
    """Search for a student by ID and display their details."""
    print("\n--- Search Student ---")
    if not manager.get_all_students():
        print("No student records available to search.")
        return

    try:
        student_id = input("Enter Student ID to search: ")
        student = manager.search_student(student_id)
        print("\nStudent Record Found:")
        student.display_details()
    except (InvalidStudentDataError, StudentNotFoundError) as exc:
        print(f"\n[Error] {exc}")


def prompt_for_update(manager):
    """Update an existing student's details."""
    print("\n--- Update Student ---")
    if not manager.get_all_students():
        print("No student records available to update.")
        return

    try:
        student_id = input("Enter Student ID to update: ")
        student = manager.search_student(student_id)
        print("\nCurrent Details:")
        student.display_details()
        print("Enter new values (press Enter to keep the current value):")

        name_in = input(f"Name [{student.name}]: ").strip()
        dept_in = input(f"Department [{student.department}]: ").strip()
        year_in = input(f"Year [{student.year}]: ").strip()
        py_in = input(f"Python Marks [{student.python_marks}]: ").strip()
        java_in = input(f"Java Marks [{student.java_marks}]: ").strip()
        dsa_in = input(f"DSA Marks [{student.dsa_marks}]: ").strip()

        updated_student = manager.update_student(
            student_id=student.student_id,
            name=name_in if name_in != "" else None,
            department=dept_in if dept_in != "" else None,
            year=year_in if year_in != "" else None,
            python_marks=py_in if py_in != "" else None,
            java_marks=java_in if java_in != "" else None,
            dsa_marks=dsa_in if dsa_in != "" else None,
        )
        print(f"\n[Success] Student '{updated_student.student_id}' updated and saved!")
    except (InvalidStudentDataError, StudentNotFoundError, OSError) as exc:
        print(f"\n[Error] {exc}")


def prompt_for_delete(manager):
    """Delete a student record by ID."""
    print("\n--- Delete Student ---")
    if not manager.get_all_students():
        print("No student records available to delete.")
        return

    try:
        student_id = input("Enter Student ID to delete: ")
        deleted = manager.delete_student(student_id)
        print(f"\n[Success] Student '{deleted.name}' (ID: {deleted.student_id}) deleted.")
    except (InvalidStudentDataError, StudentNotFoundError, OSError) as exc:
        print(f"\n[Error] {exc}")


def prompt_for_average(manager):
    """Calculate and display average marks for a student or all students."""
    print("\n--- Calculate Average Marks ---")
    students = manager.get_all_students()
    if not students:
        print("No student records available to calculate averages.")
        return

    try:
        choice = input("Enter Student ID (or type 'ALL' for all students): ").strip()
        if choice.lower() == "all":
            print("\n" + "-" * 55)
            print(f"{'ID':<12} {'Name':<20} {'Average':<10} {'Grade':<6}")
            print("-" * 55)
            for s in students:
                print(
                    f"{s.student_id:<12} {s.name:<20} "
                    f"{s.calculate_average():<10.2f} {s.get_grade():<6}"
                )
            print("-" * 55)
            print(f"Overall Class Average: {manager.calculate_class_average():.2f}")
        else:
            student = manager.search_student(choice)
            avg = manager.calculate_student_average(choice)
            print(f"\nStudent Name : {student.name} (ID: {student.student_id})")
            print(
                f"Marks        : Python={student.python_marks}, "
                f"Java={student.java_marks}, DSA={student.dsa_marks}"
            )
            print(f"Total Marks  : {student.calculate_total()} / 300")
            print(f"Average Marks: {avg:.2f}")
            print(f"Grade        : {student.get_grade()}")
    except (InvalidStudentDataError, StudentNotFoundError) as exc:
        print(f"\n[Error] {exc}")


def display_menu():
    """Display the main menu options."""
    print("\n" + "=" * 40)
    print("       STUDENT MANAGEMENT SYSTEM")
    print("=" * 40)
    print("1. Add Student")
    print("2. Display All Students")
    print("3. Search Student")
    print("4. Update Student")
    print("5. Delete Student")
    print("6. Calculate Average Marks")
    print("7. Exit")
    print("=" * 40)


def main():
    """Run the main interactive console loop."""
    manager = StudentManager()
    print("Welcome to the Student Management System!")

    while True:
        display_menu()
        try:
            choice_input = input("Enter your choice (1-7): ").strip()
            if not choice_input:
                raise ValueError("Menu choice cannot be empty.")
            choice = int(choice_input)

            if choice == 1:
                prompt_for_new_student(manager)
            elif choice == 2:
                manager.display_all_students()
            elif choice == 3:
                prompt_for_search(manager)
            elif choice == 4:
                prompt_for_update(manager)
            elif choice == 5:
                prompt_for_delete(manager)
            elif choice == 6:
                prompt_for_average(manager)
            elif choice == 7:
                print("\nThank you for using the Student Management System. Goodbye!")
                break
            else:
                print("\n[Error] Invalid menu choice. Please enter a number between 1 and 7.")

        except ValueError as exc:
            print(f"\n[Error] Invalid menu input ({exc}). Please enter a number from 1 to 7.")
        except (KeyboardInterrupt, EOFError):
            print("\n\nProgram interrupted. Exiting safely...")
            break


if __name__ == "__main__":
    main()
