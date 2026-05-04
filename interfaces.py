"""
Repository Interfaces — RPL System
====================================
Defines the generic Repository[T, ID] interface and all entity-specific
sub-interfaces for the RPL domain model.

Design rationale:
  - Generic base keeps CRUD contract DRY; all entities share the same operations.
  - Entity-specific interfaces add domain query methods (e.g. find_by_student_id)
    without polluting the generic base.
  - All implementations depend only on these interfaces, never on concrete classes,
    honouring the Dependency Inversion Principle.
"""
from abc import ABC, abstractmethod
from typing import Generic, TypeVar, Optional, List

T = TypeVar("T")   # Domain entity type
ID = TypeVar("ID") # Primary key type (usually str)


# ════════════════════════════════════════════════════════════════════════════════
# Generic Repository Interface
# ════════════════════════════════════════════════════════════════════════════════

class Repository(ABC, Generic[T, ID]):
    """
    Generic CRUD repository interface.
    Every entity-specific repository must implement these six operations.
    """

    @abstractmethod
    def save(self, entity: T) -> None:
        """Create or update an entity (upsert semantics)."""
        pass

    @abstractmethod
    def find_by_id(self, entity_id: ID) -> Optional[T]:
        """Return the entity with the given ID, or None if not found."""
        pass

    @abstractmethod
    def find_all(self) -> List[T]:
        """Return all stored entities."""
        pass

    @abstractmethod
    def delete(self, entity_id: ID) -> bool:
        """Delete the entity with the given ID. Returns True if it existed."""
        pass

    @abstractmethod
    def count(self) -> int:
        """Return the total number of stored entities."""
        pass

    @abstractmethod
    def exists(self, entity_id: ID) -> bool:
        """Return True if an entity with this ID exists."""
        pass


# ════════════════════════════════════════════════════════════════════════════════
# Entity-Specific Repository Interfaces
# ════════════════════════════════════════════════════════════════════════════════

class StudentRepository(Repository, ABC):
    """Repository interface for Student entities."""

    @abstractmethod
    def find_by_email(self, email: str) -> Optional[object]:
        """Find a student by their email address."""
        pass

    @abstractmethod
    def find_by_status(self, status: str) -> List[object]:
        """Return all students with the given status."""
        pass


class RPLApplicationRepository(Repository, ABC):
    """Repository interface for RPLApplication entities."""

    @abstractmethod
    def find_by_student_id(self, student_id: str) -> List[object]:
        """Return all applications submitted by a specific student."""
        pass

    @abstractmethod
    def find_by_status(self, status: str) -> List[object]:
        """Return all applications with the given status."""
        pass

    @abstractmethod
    def find_active_by_student(self, student_id: str) -> List[object]:
        """Return only Pending or UnderReview applications for a student."""
        pass


class ModuleRequestRepository(Repository, ABC):
    """Repository interface for ModuleRequest entities."""

    @abstractmethod
    def find_by_application_id(self, application_id: str) -> List[object]:
        """Return all module requests belonging to a given application."""
        pass

    @abstractmethod
    def find_by_module_code(self, module_code: str) -> List[object]:
        """Return all module requests for a specific academic module."""
        pass

    @abstractmethod
    def find_by_status(self, status: str) -> List[object]:
        """Return all module requests with the given status."""
        pass


class EvidenceDocumentRepository(Repository, ABC):
    """Repository interface for EvidenceDocument entities."""

    @abstractmethod
    def find_by_module_request_id(self, module_request_id: str) -> List[object]:
        """Return all documents attached to a given module request."""
        pass

    @abstractmethod
    def find_by_verification_status(self, status: str) -> List[object]:
        """Return documents filtered by verification status."""
        pass


class AssessorRepository(Repository, ABC):
    """Repository interface for Assessor entities."""

    @abstractmethod
    def find_by_department(self, department: str) -> List[object]:
        """Return all assessors in a given department."""
        pass

    @abstractmethod
    def find_available(self) -> List[object]:
        """Return all assessors whose availability_status is 'Available'."""
        pass


class AcademicModuleRepository(Repository, ABC):
    """Repository interface for AcademicModule entities."""

    @abstractmethod
    def find_by_faculty(self, faculty: str) -> List[object]:
        """Return all modules belonging to a given faculty."""
        pass

    @abstractmethod
    def find_active(self) -> List[object]:
        """Return all active (non-deactivated) modules."""
        pass

    @abstractmethod
    def find_by_nqf_level(self, nqf_level: int) -> List[object]:
        """Return all modules at a specific NQF level."""
        pass


class AssessmentReportRepository(Repository, ABC):
    """Repository interface for AssessmentReport entities."""

    @abstractmethod
    def find_by_application_id(self, application_id: str) -> Optional[object]:
        """Return the report for a given application."""
        pass

    @abstractmethod
    def find_by_assessor_id(self, assessor_id: str) -> List[object]:
        """Return all reports written by a given assessor."""
        pass


class NotificationRepository(Repository, ABC):
    """Repository interface for Notification entities."""

    @abstractmethod
    def find_by_recipient_id(self, recipient_id: str) -> List[object]:
        """Return all notifications sent to a recipient."""
        pass

    @abstractmethod
    def find_unread_by_recipient(self, recipient_id: str) -> List[object]:
        """Return only unread notifications for a recipient."""
        pass
