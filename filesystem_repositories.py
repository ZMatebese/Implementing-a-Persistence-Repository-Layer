"""
Filesystem Repository Implementation — RPL System
===================================================
Persists Student and RPLApplication entities as JSON files.
This shows how a new storage backend can be swapped in without
changing any business logic or service code — only the repository
implementation changes.

All other entity types follow the same pattern; only Student and
RPLApplication are fully implemented here as representative examples.
The remaining classes are documented stubs showing the extension point.
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from typing import Optional, List
from datetime import datetime

from repositories.interfaces import StudentRepository, RPLApplicationRepository
from src.student import Student, StudentProfile
from src.rpl_application import RPLApplication
from src.module_request import ModuleRequest


# ─── Serialisation helpers ────────────────────────────────────────────────────

def _student_to_dict(student: Student) -> dict:
    return {
        "student_id": student.student_id,
        "full_name": student.full_name,
        "email": student.email,
        "phone": student.phone,
        "status": student.status,
        "registration_date": student.registration_date.isoformat(),
        "qualifications": student.profile.qualifications,
        "work_experience": student.profile.work_experience,
        "institutions": student.profile.institutions,
    }


def _dict_to_student(data: dict) -> Student:
    student = Student(
        data["student_id"], data["full_name"],
        data["email"], data.get("phone", "")
    )
    student.status = data.get("status", "Active")
    for q in data.get("qualifications", []):
        student.profile.add_qualification(q)
    for e in data.get("work_experience", []):
        student.profile.add_work_experience(e)
    for i in data.get("institutions", []):
        student.profile.add_institution(i)
    return student


def _application_to_dict(app: RPLApplication) -> dict:
    return {
        "application_id": app.application_id,
        "student_id": app.student_id,
        "status": app.status,
        "application_fee": app.application_fee,
        "payment_status": app.payment_status,
        "submission_date": app.submission_date.isoformat() if app.submission_date else None,
        "module_requests": [
            {
                "module_request_id": mr.module_request_id,
                "module_code": mr.module_code,
                "module_name": mr.module_name,
                "credits": mr.credits,
                "justification": mr.justification,
                "request_status": mr.request_status,
            }
            for mr in app.module_requests
        ],
    }


def _dict_to_application(data: dict) -> RPLApplication:
    app = RPLApplication(data["application_id"], data["student_id"])
    for mr_data in data.get("module_requests", []):
        mr = ModuleRequest(
            mr_data["module_request_id"], mr_data["module_code"],
            mr_data["module_name"], mr_data["credits"],
            mr_data.get("justification", "")
        )
        app.add_module_request(mr)
    return app


# ════════════════════════════════════════════════════════════════════════════════
# FileSystemStudentRepository
# ════════════════════════════════════════════════════════════════════════════════

class FileSystemStudentRepository(StudentRepository):
    """
    Persists Student objects to a JSON file.
    Storage format: { "student_id": { ...student dict... }, ... }
    """

    def __init__(self, file_path: str = "data/students.json"):
        self._file_path = file_path
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        if not os.path.exists(file_path):
            self._write({})

    # ── Internal helpers ──────────────────────────────────────────────────────

    def _read(self) -> dict:
        with open(self._file_path, "r") as f:
            return json.load(f)

    def _write(self, data: dict) -> None:
        with open(self._file_path, "w") as f:
            json.dump(data, f, indent=2)

    # ── CRUD ──────────────────────────────────────────────────────────────────

    def save(self, student: Student) -> None:
        all_students = self._read()
        all_students[student.student_id] = _student_to_dict(student)
        self._write(all_students)

    def find_by_id(self, entity_id: str) -> Optional[Student]:
        data = self._read().get(entity_id)
        return _dict_to_student(data) if data else None

    def find_all(self) -> List[Student]:
        return [_dict_to_student(d) for d in self._read().values()]

    def delete(self, entity_id: str) -> bool:
        all_students = self._read()
        if entity_id in all_students:
            del all_students[entity_id]
            self._write(all_students)
            return True
        return False

    def count(self) -> int:
        return len(self._read())

    def exists(self, entity_id: str) -> bool:
        return entity_id in self._read()

    # ── Domain queries ────────────────────────────────────────────────────────

    def find_by_email(self, email: str) -> Optional[Student]:
        for data in self._read().values():
            if data["email"] == email:
                return _dict_to_student(data)
        return None

    def find_by_status(self, status: str) -> List[Student]:
        return [
            _dict_to_student(d) for d in self._read().values()
            if d.get("status") == status
        ]


# ════════════════════════════════════════════════════════════════════════════════
# FileSystemRPLApplicationRepository
# ════════════════════════════════════════════════════════════════════════════════

class FileSystemRPLApplicationRepository(RPLApplicationRepository):
    """Persists RPLApplication objects to a JSON file."""

    def __init__(self, file_path: str = "data/applications.json"):
        self._file_path = file_path
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        if not os.path.exists(file_path):
            self._write({})

    def _read(self) -> dict:
        with open(self._file_path, "r") as f:
            return json.load(f)

    def _write(self, data: dict) -> None:
        with open(self._file_path, "w") as f:
            json.dump(data, f, indent=2)

    def save(self, application: RPLApplication) -> None:
        all_apps = self._read()
        all_apps[application.application_id] = _application_to_dict(application)
        self._write(all_apps)

    def find_by_id(self, entity_id: str) -> Optional[RPLApplication]:
        data = self._read().get(entity_id)
        return _dict_to_application(data) if data else None

    def find_all(self) -> List[RPLApplication]:
        return [_dict_to_application(d) for d in self._read().values()]

    def delete(self, entity_id: str) -> bool:
        all_apps = self._read()
        if entity_id in all_apps:
            del all_apps[entity_id]
            self._write(all_apps)
            return True
        return False

    def count(self) -> int:
        return len(self._read())

    def exists(self, entity_id: str) -> bool:
        return entity_id in self._read()

    def find_by_student_id(self, student_id: str) -> List[RPLApplication]:
        return [
            _dict_to_application(d) for d in self._read().values()
            if d["student_id"] == student_id
        ]

    def find_by_status(self, status: str) -> List[RPLApplication]:
        return [
            _dict_to_application(d) for d in self._read().values()
            if d["status"] == status
        ]

    def find_active_by_student(self, student_id: str) -> List[RPLApplication]:
        active = {"Pending", "UnderReview"}
        return [
            _dict_to_application(d) for d in self._read().values()
            if d["student_id"] == student_id and d["status"] in active
        ]
