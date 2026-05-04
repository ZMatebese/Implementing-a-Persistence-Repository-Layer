"""
In-Memory Repository Implementations — RPL System
===================================================
All repositories use a plain Python dict (equivalent to a HashMap) as the
backing store. This makes CRUD operations O(1) for save/find/delete and
enables fast unit tests with zero external dependencies.

Each class:
  1. Inherits from the entity-specific interface in repositories/interfaces.py
  2. Stores objects in self._storage: dict[str, Entity]
  3. Implements every abstract method from Repository and its sub-interface
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from typing import Optional, List, Dict
from repositories.interfaces import (
    StudentRepository, RPLApplicationRepository,
    ModuleRequestRepository, EvidenceDocumentRepository,
    AssessorRepository, AcademicModuleRepository,
    AssessmentReportRepository, NotificationRepository,
)
from src.student import Student
from src.rpl_application import RPLApplication, Notification
from src.module_request import ModuleRequest, EvidenceDocument
from src.assessor import Assessor, AcademicModule, AssessmentReport


# ─── Helper mixin ─────────────────────────────────────────────────────────────

class _InMemoryBase:
    """Shared HashMap storage and generic CRUD for all in-memory repos."""

    def __init__(self):
        self._storage: Dict[str, object] = {}

    def find_all(self) -> List[object]:
        return list(self._storage.values())

    def delete(self, entity_id: str) -> bool:
        if entity_id in self._storage:
            del self._storage[entity_id]
            return True
        return False

    def count(self) -> int:
        return len(self._storage)

    def exists(self, entity_id: str) -> bool:
        return entity_id in self._storage


# ════════════════════════════════════════════════════════════════════════════════
# 1. InMemoryStudentRepository
# ════════════════════════════════════════════════════════════════════════════════

class InMemoryStudentRepository(_InMemoryBase, StudentRepository):
    """HashMap-backed repository for Student entities."""

    def save(self, student: Student) -> None:
        self._storage[student.student_id] = student

    def find_by_id(self, entity_id: str) -> Optional[Student]:
        return self._storage.get(entity_id)

    def find_by_email(self, email: str) -> Optional[Student]:
        for student in self._storage.values():
            if student.email == email:
                return student
        return None

    def find_by_status(self, status: str) -> List[Student]:
        return [s for s in self._storage.values() if s.status == status]


# ════════════════════════════════════════════════════════════════════════════════
# 2. InMemoryRPLApplicationRepository
# ════════════════════════════════════════════════════════════════════════════════

class InMemoryRPLApplicationRepository(_InMemoryBase, RPLApplicationRepository):
    """HashMap-backed repository for RPLApplication entities."""

    def save(self, application: RPLApplication) -> None:
        self._storage[application.application_id] = application

    def find_by_id(self, entity_id: str) -> Optional[RPLApplication]:
        return self._storage.get(entity_id)

    def find_by_student_id(self, student_id: str) -> List[RPLApplication]:
        return [a for a in self._storage.values() if a.student_id == student_id]

    def find_by_status(self, status: str) -> List[RPLApplication]:
        return [a for a in self._storage.values() if a.status == status]

    def find_active_by_student(self, student_id: str) -> List[RPLApplication]:
        """Return Pending or UnderReview applications for a student (BR-001 check)."""
        active_statuses = {"Pending", "UnderReview"}
        return [
            a for a in self._storage.values()
            if a.student_id == student_id and a.status in active_statuses
        ]


# ════════════════════════════════════════════════════════════════════════════════
# 3. InMemoryModuleRequestRepository
# ════════════════════════════════════════════════════════════════════════════════

class InMemoryModuleRequestRepository(_InMemoryBase, ModuleRequestRepository):
    """
    HashMap-backed repository for ModuleRequest entities.
    Module requests are stored independently so they can be queried
    across applications (e.g. "how many CS301 requests are pending?").
    """

    # Maps module_request_id → application_id for reverse lookup
    def __init__(self):
        super().__init__()
        self._app_index: Dict[str, str] = {}   # mr_id → app_id

    def save(self, module_request: ModuleRequest,
             application_id: str = "") -> None:
        self._storage[module_request.module_request_id] = module_request
        if application_id:
            self._app_index[module_request.module_request_id] = application_id

    def find_by_id(self, entity_id: str) -> Optional[ModuleRequest]:
        return self._storage.get(entity_id)

    def find_by_application_id(self, application_id: str) -> List[ModuleRequest]:
        matching_ids = [
            mr_id for mr_id, app_id in self._app_index.items()
            if app_id == application_id
        ]
        return [self._storage[mid] for mid in matching_ids if mid in self._storage]

    def find_by_module_code(self, module_code: str) -> List[ModuleRequest]:
        return [
            mr for mr in self._storage.values()
            if mr.module_code == module_code
        ]

    def find_by_status(self, status: str) -> List[ModuleRequest]:
        return [mr for mr in self._storage.values() if mr.request_status == status]


# ════════════════════════════════════════════════════════════════════════════════
# 4. InMemoryEvidenceDocumentRepository
# ════════════════════════════════════════════════════════════════════════════════

class InMemoryEvidenceDocumentRepository(_InMemoryBase, EvidenceDocumentRepository):
    """HashMap-backed repository for EvidenceDocument entities."""

    def __init__(self):
        super().__init__()
        self._mr_index: Dict[str, str] = {}   # doc_id → module_request_id

    def save(self, document: EvidenceDocument,
             module_request_id: str = "") -> None:
        self._storage[document.document_id] = document
        if module_request_id:
            self._mr_index[document.document_id] = module_request_id

    def find_by_id(self, entity_id: str) -> Optional[EvidenceDocument]:
        return self._storage.get(entity_id)

    def find_by_module_request_id(self, module_request_id: str) -> List[EvidenceDocument]:
        matching_ids = [
            doc_id for doc_id, mr_id in self._mr_index.items()
            if mr_id == module_request_id
        ]
        return [self._storage[did] for did in matching_ids if did in self._storage]

    def find_by_verification_status(self, status: str) -> List[EvidenceDocument]:
        return [
            doc for doc in self._storage.values()
            if doc.verification_status == status
        ]


# ════════════════════════════════════════════════════════════════════════════════
# 5. InMemoryAssessorRepository
# ════════════════════════════════════════════════════════════════════════════════

class InMemoryAssessorRepository(_InMemoryBase, AssessorRepository):
    """HashMap-backed repository for Assessor entities."""

    def save(self, assessor: Assessor) -> None:
        self._storage[assessor.assessor_id] = assessor

    def find_by_id(self, entity_id: str) -> Optional[Assessor]:
        return self._storage.get(entity_id)

    def find_by_department(self, department: str) -> List[Assessor]:
        return [a for a in self._storage.values() if a.department == department]

    def find_available(self) -> List[Assessor]:
        return [
            a for a in self._storage.values()
            if a.availability_status == "Available"
        ]


# ════════════════════════════════════════════════════════════════════════════════
# 6. InMemoryAcademicModuleRepository
# ════════════════════════════════════════════════════════════════════════════════

class InMemoryAcademicModuleRepository(_InMemoryBase, AcademicModuleRepository):
    """HashMap-backed repository for AcademicModule entities."""

    def save(self, module: AcademicModule) -> None:
        self._storage[module.module_code] = module

    def find_by_id(self, entity_id: str) -> Optional[AcademicModule]:
        return self._storage.get(entity_id)

    def find_by_faculty(self, faculty: str) -> List[AcademicModule]:
        return [m for m in self._storage.values() if m.faculty == faculty]

    def find_active(self) -> List[AcademicModule]:
        return [m for m in self._storage.values() if m.is_active]

    def find_by_nqf_level(self, nqf_level: int) -> List[AcademicModule]:
        return [m for m in self._storage.values() if m.nqf_level == nqf_level]


# ════════════════════════════════════════════════════════════════════════════════
# 7. InMemoryAssessmentReportRepository
# ════════════════════════════════════════════════════════════════════════════════

class InMemoryAssessmentReportRepository(_InMemoryBase, AssessmentReportRepository):
    """HashMap-backed repository for AssessmentReport entities."""

    def save(self, report: AssessmentReport) -> None:
        self._storage[report.report_id] = report

    def find_by_id(self, entity_id: str) -> Optional[AssessmentReport]:
        return self._storage.get(entity_id)

    def find_by_application_id(self, application_id: str) -> Optional[AssessmentReport]:
        for report in self._storage.values():
            if report.application_id == application_id:
                return report
        return None

    def find_by_assessor_id(self, assessor_id: str) -> List[AssessmentReport]:
        return [r for r in self._storage.values() if r.assessor_id == assessor_id]


# ════════════════════════════════════════════════════════════════════════════════
# 8. InMemoryNotificationRepository
# ════════════════════════════════════════════════════════════════════════════════

class InMemoryNotificationRepository(_InMemoryBase, NotificationRepository):
    """HashMap-backed repository for Notification entities."""

    def save(self, notification: Notification) -> None:
        self._storage[notification.notification_id] = notification

    def find_by_id(self, entity_id: str) -> Optional[Notification]:
        return self._storage.get(entity_id)

    def find_by_recipient_id(self, recipient_id: str) -> List[Notification]:
        return [
            n for n in self._storage.values()
            if n.recipient_id == recipient_id
        ]

    def find_unread_by_recipient(self, recipient_id: str) -> List[Notification]:
        return [
            n for n in self._storage.values()
            if n.recipient_id == recipient_id and not n.is_read
        ]
