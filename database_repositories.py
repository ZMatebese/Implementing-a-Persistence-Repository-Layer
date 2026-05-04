"""
Database Repository Stubs — RPL System
========================================
These stubs show how a future SQL/NoSQL database backend would be
wired in. They implement the same interfaces as the in-memory and
filesystem implementations, so swapping backends requires only a
change at the factory/DI configuration level — no business logic changes.

Implementation notes (for future developers):
  - Replace `pass` / `raise NotImplementedError` with real SQL queries
    using SQLAlchemy, psycopg2, or a similar ORM/driver.
  - The __init__ should accept a connection string or SQLAlchemy Session.
  - Table schemas should mirror each entity's attributes.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from typing import Optional, List
from repositories.interfaces import (
    StudentRepository, RPLApplicationRepository,
    AssessorRepository, AcademicModuleRepository,
    AssessmentReportRepository,
)


class DatabaseStudentRepository(StudentRepository):
    """
    Stub: SQL-backed Student repository.
    Future implementation: connect to PostgreSQL via SQLAlchemy.

    Example table:
        CREATE TABLE students (
            student_id   VARCHAR(50) PRIMARY KEY,
            full_name    VARCHAR(255) NOT NULL,
            email        VARCHAR(255) UNIQUE NOT NULL,
            phone        VARCHAR(50),
            status       VARCHAR(50) DEFAULT 'Active',
            created_at   TIMESTAMP DEFAULT NOW()
        );
    """

    def __init__(self, connection_string: str = ""):
        self._connection_string = connection_string
        # Future: self._engine = create_engine(connection_string)
        # Future: self._session = Session(self._engine)

    def save(self, entity) -> None:
        # Future: INSERT INTO students ... ON CONFLICT UPDATE ...
        raise NotImplementedError("DatabaseStudentRepository.save() not yet implemented.")

    def find_by_id(self, entity_id: str) -> Optional[object]:
        # Future: SELECT * FROM students WHERE student_id = :id
        raise NotImplementedError

    def find_all(self) -> List[object]:
        # Future: SELECT * FROM students
        raise NotImplementedError

    def delete(self, entity_id: str) -> bool:
        # Future: DELETE FROM students WHERE student_id = :id
        raise NotImplementedError

    def count(self) -> int:
        # Future: SELECT COUNT(*) FROM students
        raise NotImplementedError

    def exists(self, entity_id: str) -> bool:
        # Future: SELECT EXISTS(SELECT 1 FROM students WHERE student_id = :id)
        raise NotImplementedError

    def find_by_email(self, email: str) -> Optional[object]:
        # Future: SELECT * FROM students WHERE email = :email
        raise NotImplementedError

    def find_by_status(self, status: str) -> List[object]:
        # Future: SELECT * FROM students WHERE status = :status
        raise NotImplementedError


class DatabaseRPLApplicationRepository(RPLApplicationRepository):
    """
    Stub: SQL-backed RPLApplication repository.

    Example table:
        CREATE TABLE rpl_applications (
            application_id   VARCHAR(50) PRIMARY KEY,
            student_id       VARCHAR(50) REFERENCES students(student_id),
            status           VARCHAR(50) DEFAULT 'Draft',
            application_fee  DECIMAL(10,2),
            payment_status   VARCHAR(50) DEFAULT 'Unpaid',
            submission_date  TIMESTAMP
        );
    """

    def __init__(self, connection_string: str = ""):
        self._connection_string = connection_string

    def save(self, entity) -> None:
        raise NotImplementedError

    def find_by_id(self, entity_id: str) -> Optional[object]:
        raise NotImplementedError

    def find_all(self) -> List[object]:
        raise NotImplementedError

    def delete(self, entity_id: str) -> bool:
        raise NotImplementedError

    def count(self) -> int:
        raise NotImplementedError

    def exists(self, entity_id: str) -> bool:
        raise NotImplementedError

    def find_by_student_id(self, student_id: str) -> List[object]:
        # Future: SELECT * FROM rpl_applications WHERE student_id = :sid
        raise NotImplementedError

    def find_by_status(self, status: str) -> List[object]:
        raise NotImplementedError

    def find_active_by_student(self, student_id: str) -> List[object]:
        # Future: SELECT * FROM rpl_applications
        #         WHERE student_id = :sid AND status IN ('Pending','UnderReview')
        raise NotImplementedError
