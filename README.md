# Student Management System

A console-based Python 3 application for managing student academic records using Object-Oriented Programming (OOP), JSON file handling, and exception handling.

## Features
- Add new student records (with duplicate ID and input validation)
- Display all student records in a formatted table
- Search for a student by Student ID
- Update existing student details (with partial updates and validation rollback)
- Delete student records
- Calculate individual and class average marks (with letter grade)
- Persistent storage using `students.json` (auto-loads on startup and auto-saves on changes)

## OOP & Python Concepts Demonstrated
- **Classes & Objects**: `Person`, `Student`, `StudentManager`
- **Abstraction**: `Person(ABC)` with abstract methods (`display_details`, `to_dict`) and high-level `StudentManager` operations
- **Inheritance**: `Student` inherits from `Person`
- **Encapsulation**: Private attributes (`__name`, `__student_id`, `__department`, `__year`, `__marks`, `__students`, `__file_path`) with `@property` getters and validated setters
- **File Handling**: Reading/writing JSON with `json.load`/`json.loads` and `json.dump`
- **Exception Handling**: Custom exceptions (`InvalidStudentDataError`, `DuplicateStudentError`, `StudentNotFoundError`) and built-in exception handling (`ValueError`, `FileNotFoundError`, `json.JSONDecodeError`, `OSError`)

## Project Structure
```text
Student_Management_System/
│
├── student_management.py
├── students.json
└── README.md
```

## How to Run
```bash
cd Student_Management_System
python student_management.py
```
