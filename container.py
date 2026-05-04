"""
Dependency Injection Container — RPL System
=============================================
Pattern: Dependency Injection (DI)

The RPLServiceContainer holds all repository instances and injects them
into service classes. Services never construct their own repositories —
they receive them through their constructors (constructor injection).

Why DI alongside the Factory?
  - The Factory decides WHICH implementation to create.
  - The Container manages the LIFETIME of instances and wires
    them into services automatically.
  - Swapping backends for tests: construct a container with 'memory';
    for production: construct with 'filesystem' or 'database'.

Usage:
    # Production (filesystem)
    container = RPLServiceContainer(storage_type="filesystem",
                                    file_path_prefix="data/")

    # Testing (in-memory, no disk I/O)
    container = RPLServiceContainer(storage_type="memory")

    service = container.application_service
    service.submit_new_application(...)
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from factories.repository_factory import RepositoryFactory


class RPLServiceContainer:
    """
    DI container: creates all repositories via the factory and
    injects them into every service that needs them.
    """

    def __init__(self, storage_type: str = "memory", **kwargs):
        self._storage_type = storage_type
        self._kwargs = kwargs

        # Build all repositories (lazy singletons within this container)
        self._student_repo = RepositoryFactory.get_student_repository(
            storage_type, **kwargs
        )
        self._application_repo = RepositoryFactory.get_application_repository(
            storage_type, **{
                k: v.replace("students", "applications")
                for k, v in kwargs.items()
                if isinstance(v, str)
            } if storage_type == "filesystem" else kwargs
        )
        self._module_request_repo = RepositoryFactory.get_module_request_repository(
            "memory"  # Only in-memory available now; factory guards the rest
        )
        self._evidence_repo = RepositoryFactory.get_evidence_repository("memory")
        self._assessor_repo = RepositoryFactory.get_assessor_repository("memory")
        self._academic_module_repo = RepositoryFactory.get_academic_module_repository("memory")
        self._report_repo = RepositoryFactory.get_assessment_report_repository("memory")
        self._notification_repo = RepositoryFactory.get_notification_repository("memory")

        # Instantiate services with injected repositories
        self._application_service = ApplicationService(
            self._student_repo,
            self._application_repo,
            self._module_request_repo,
            self._notification_repo,
        )
        self._assessor_service = AssessorService(
            self._assessor_repo,
            self._application_repo,
            self._report_repo,
        )

    # ── Repository accessors ──────────────────────────────────────────────────
    @property
    def student_repo(self): return self._student_repo
    @property
    def application_repo(self): return self._application_repo
    @property
    def module_request_repo(self): return self._module_request_repo
    @property
    def evidence_repo(self): return self._evidence_repo
    @property
    def assessor_repo(self): return self._assessor_repo
    @property
    def academic_module_repo(self): return self._academic_module_repo
    @property
    def report_repo(self): return self._report_repo
    @property
    def notification_repo(self): return self._notification_repo

    # ── Service accessors ─────────────────────────────────────────────────────
    @property
    def application_service(self): return self._application_service
    @property
    def assessor_service(self): return self._assessor_service


# ════════════════════════════════════════════════════════════════════════════════
# Service Classes (receive repos via constructor injection)
# ════════════════════════════════════════════════════════════════════════════════

class ApplicationService:
    """
    Orchestrates RPL application workflows.
    Receives all required repositories via constructor injection —
    never creates or imports concrete repo classes itself.
    """

    def __init__(self, student_repo, application_repo,
                 module_request_repo, notification_repo):
        self._students = student_repo
        self._applications = application_repo
        self._module_requests = module_request_repo
        self._notifications = notification_repo

    def register_student(self, student) -> None:
        """Save a new student to the repository."""
        self._students.save(student)

    def submit_new_application(self, application) -> bool:
        """Submit an application and persist it."""
        result = application.submit()
        self._applications.save(application)
        for mr in application.module_requests:
            self._module_requests.save(mr, application.application_id)
        return result

    def get_student_applications(self, student_id: str) -> list:
        return self._applications.find_by_student_id(student_id)

    def get_active_applications(self, student_id: str) -> list:
        return self._applications.find_active_by_student(student_id)

    def withdraw_application(self, application_id: str) -> bool:
        app = self._applications.find_by_id(application_id)
        if not app:
            raise ValueError(f"Application {application_id} not found.")
        result = app.withdraw()
        self._applications.save(app)
        return result

    def get_applications_by_status(self, status: str) -> list:
        return self._applications.find_by_status(status)


class AssessorService:
    """
    Orchestrates assessor workflows.
    Injected with assessor, application, and report repositories.
    """

    def __init__(self, assessor_repo, application_repo, report_repo):
        self._assessors = assessor_repo
        self._applications = application_repo
        self._reports = report_repo

    def register_assessor(self, assessor) -> None:
        self._assessors.save(assessor)

    def assign_to_application(self, assessor_id: str,
                               application_id: str) -> str:
        assessor = self._assessors.find_by_id(assessor_id)
        application = self._applications.find_by_id(application_id)
        if not assessor or not application:
            raise ValueError("Assessor or application not found.")
        application.update_status("UnderReview")
        self._applications.save(application)
        return f"Assessor {assessor_id} assigned to {application_id}."

    def write_report(self, assessor_id: str, application_id: str,
                     recommendation: str, comments: str):
        assessor = self._assessors.find_by_id(assessor_id)
        if not assessor:
            raise ValueError(f"Assessor {assessor_id} not found.")
        report = assessor.write_assessment_report(
            application_id, recommendation, comments
        )
        self._reports.save(report)
        return report

    def get_available_assessors(self) -> list:
        return self._assessors.find_available()


# ── Demo ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import sys
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from src.student import Student
    from src.rpl_application import RPLApplication
    from src.module_request import ModuleRequest

    print("=== DI Container Demo ===\n")

    # Wire everything with in-memory backend
    container = RPLServiceContainer(storage_type="memory")
    svc = container.application_service

    # Register a student
    student = Student("STU-001", "Lerato Dlamini", "lerato@rpl.ac.za")
    svc.register_student(student)
    print(f"Registered: {container.student_repo.find_by_id('STU-001')}")

    # Submit an application
    app = RPLApplication("APP-001", "STU-001")
    mr = ModuleRequest("MR-001", "CS301", "Data Structures", 16, "Self-taught")
    app.add_module_request(mr)
    svc.submit_new_application(app)
    print(f"Applications for STU-001: {len(svc.get_student_applications('STU-001'))}")
    print(f"Active applications: {len(svc.get_active_applications('STU-001'))}")
