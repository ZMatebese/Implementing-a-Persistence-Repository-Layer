"""
Repository Factory — RPL System
==================================
Pattern: Factory Pattern (storage abstraction mechanism)

The RepositoryFactory is the single place where storage backend selection
happens. Callers ask for a repository by entity name and storage type;
the factory returns the correct implementation.

Benefits:
  - Business logic never imports concrete repository classes directly.
  - Switching from "memory" to "filesystem" to "database" is a one-line
    config change at the factory call site.
  - New backends (e.g. MongoDB, REST API) can be added without touching
    existing code (Open/Closed Principle).

Supported storage types:
  "memory"      → In-memory HashMap (default; fast tests, no persistence)
  "filesystem"  → JSON file persistence (survives process restarts)
  "database"    → SQL database (stub — ready for full implementation)
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from repositories.inmemory.in_memory_repositories import (
    InMemoryStudentRepository,
    InMemoryRPLApplicationRepository,
    InMemoryModuleRequestRepository,
    InMemoryEvidenceDocumentRepository,
    InMemoryAssessorRepository,
    InMemoryAcademicModuleRepository,
    InMemoryAssessmentReportRepository,
    InMemoryNotificationRepository,
)
from repositories.filesystem.filesystem_repositories import (
    FileSystemStudentRepository,
    FileSystemRPLApplicationRepository,
)
from repositories.database_stub.database_repositories import (
    DatabaseStudentRepository,
    DatabaseRPLApplicationRepository,
)
from repositories.interfaces import (
    StudentRepository,
    RPLApplicationRepository,
    ModuleRequestRepository,
    EvidenceDocumentRepository,
    AssessorRepository,
    AcademicModuleRepository,
    AssessmentReportRepository,
    NotificationRepository,
)

STORAGE_MEMORY = "memory"
STORAGE_FILESYSTEM = "filesystem"
STORAGE_DATABASE = "database"

VALID_STORAGE_TYPES = {STORAGE_MEMORY, STORAGE_FILESYSTEM, STORAGE_DATABASE}


class RepositoryFactory:
    """
    Static factory that returns the correct repository implementation
    based on the requested storage type.
    """

    @staticmethod
    def get_student_repository(
        storage_type: str = STORAGE_MEMORY,
        **kwargs
    ) -> StudentRepository:
        """
        Return a StudentRepository implementation.

        Args:
            storage_type: 'memory' | 'filesystem' | 'database'
            **kwargs: storage_type-specific config
                      filesystem → file_path='data/students.json'
                      database   → connection_string='postgresql://...'
        """
        _validate(storage_type)
        if storage_type == STORAGE_MEMORY:
            return InMemoryStudentRepository()
        if storage_type == STORAGE_FILESYSTEM:
            return FileSystemStudentRepository(
                file_path=kwargs.get("file_path", "data/students.json")
            )
        if storage_type == STORAGE_DATABASE:
            return DatabaseStudentRepository(
                connection_string=kwargs.get("connection_string", "")
            )

    @staticmethod
    def get_application_repository(
        storage_type: str = STORAGE_MEMORY,
        **kwargs
    ) -> RPLApplicationRepository:
        _validate(storage_type)
        if storage_type == STORAGE_MEMORY:
            return InMemoryRPLApplicationRepository()
        if storage_type == STORAGE_FILESYSTEM:
            return FileSystemRPLApplicationRepository(
                file_path=kwargs.get("file_path", "data/applications.json")
            )
        if storage_type == STORAGE_DATABASE:
            return DatabaseRPLApplicationRepository(
                connection_string=kwargs.get("connection_string", "")
            )

    @staticmethod
    def get_module_request_repository(
        storage_type: str = STORAGE_MEMORY, **kwargs
    ) -> ModuleRequestRepository:
        _validate(storage_type)
        if storage_type == STORAGE_MEMORY:
            return InMemoryModuleRequestRepository()
        raise NotImplementedError(
            f"ModuleRequestRepository for '{storage_type}' is not yet implemented."
        )

    @staticmethod
    def get_evidence_repository(
        storage_type: str = STORAGE_MEMORY, **kwargs
    ) -> EvidenceDocumentRepository:
        _validate(storage_type)
        if storage_type == STORAGE_MEMORY:
            return InMemoryEvidenceDocumentRepository()
        raise NotImplementedError(
            f"EvidenceDocumentRepository for '{storage_type}' is not yet implemented."
        )

    @staticmethod
    def get_assessor_repository(
        storage_type: str = STORAGE_MEMORY, **kwargs
    ) -> AssessorRepository:
        _validate(storage_type)
        if storage_type == STORAGE_MEMORY:
            return InMemoryAssessorRepository()
        raise NotImplementedError(
            f"AssessorRepository for '{storage_type}' is not yet implemented."
        )

    @staticmethod
    def get_academic_module_repository(
        storage_type: str = STORAGE_MEMORY, **kwargs
    ) -> AcademicModuleRepository:
        _validate(storage_type)
        if storage_type == STORAGE_MEMORY:
            return InMemoryAcademicModuleRepository()
        raise NotImplementedError(
            f"AcademicModuleRepository for '{storage_type}' is not yet implemented."
        )

    @staticmethod
    def get_assessment_report_repository(
        storage_type: str = STORAGE_MEMORY, **kwargs
    ) -> AssessmentReportRepository:
        _validate(storage_type)
        if storage_type == STORAGE_MEMORY:
            return InMemoryAssessmentReportRepository()
        raise NotImplementedError(
            f"AssessmentReportRepository for '{storage_type}' is not yet implemented."
        )

    @staticmethod
    def get_notification_repository(
        storage_type: str = STORAGE_MEMORY, **kwargs
    ) -> NotificationRepository:
        _validate(storage_type)
        if storage_type == STORAGE_MEMORY:
            return InMemoryNotificationRepository()
        raise NotImplementedError(
            f"NotificationRepository for '{storage_type}' is not yet implemented."
        )


def _validate(storage_type: str) -> None:
    if storage_type not in VALID_STORAGE_TYPES:
        raise ValueError(
            f"Unknown storage type '{storage_type}'. "
            f"Valid options: {VALID_STORAGE_TYPES}"
        )


# ── Demo ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    from src.student import Student

    print("=== Repository Factory Demo ===\n")

    # In-memory backend
    repo = RepositoryFactory.get_student_repository("memory")
    s = Student("STU-001", "Thabo Nkosi", "thabo@test.com")
    repo.save(s)
    print(f"[memory]  Found: {repo.find_by_id('STU-001')}")

    # Filesystem backend
    fs_repo = RepositoryFactory.get_student_repository(
        "filesystem", file_path="/tmp/test_students.json"
    )
    fs_repo.save(s)
    found = fs_repo.find_by_id("STU-001")
    print(f"[filesystem] Found: {found}")

    # Invalid type
    try:
        RepositoryFactory.get_student_repository("redis")
    except ValueError as e:
        print(f"\nExpected error: {e}")
