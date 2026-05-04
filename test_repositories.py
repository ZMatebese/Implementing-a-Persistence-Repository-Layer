"""
Unit Tests — Assignment 11: Repository Layer
=============================================
Run:  pytest tests/test_repositories.py -v
Cov:  pytest tests/test_repositories.py --cov=repositories --cov=factories --cov=di --cov-report=term-missing
"""
import sys, os, tempfile, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from datetime import datetime

# Domain objects
from src.student import Student
from src.rpl_application import RPLApplication, Notification
from src.module_request import ModuleRequest, EvidenceDocument
from src.assessor import Assessor, Admin, AcademicModule, AssessmentReport, AssessmentPanel

# In-memory repositories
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

# Filesystem repositories
from repositories.filesystem.filesystem_repositories import (
    FileSystemStudentRepository,
    FileSystemRPLApplicationRepository,
)

# Factory & DI
from factories.repository_factory import RepositoryFactory
from di.container import RPLServiceContainer, ApplicationService, AssessorService


# ─── Fixtures ─────────────────────────────────────────────────────────────────

@pytest.fixture
def student():
    return Student("STU-001", "Thabo Nkosi", "thabo@test.com", "082-000-0001")

@pytest.fixture
def student2():
    return Student("STU-002", "Lerato Dlamini", "lerato@test.com", "082-000-0002")

@pytest.fixture
def application(student):
    app = RPLApplication("APP-001", student.student_id)
    mr = ModuleRequest("MR-001", "CS301", "Data Structures", 16, "Industry exp")
    app.add_module_request(mr)
    return app

@pytest.fixture
def submitted_application(application):
    application.submit()
    return application

@pytest.fixture
def module_request():
    return ModuleRequest("MR-001", "CS301", "Data Structures", 16, "Self taught")

@pytest.fixture
def evidence_document():
    doc = EvidenceDocument("D001", "transcript.pdf", "pdf", "http://files/D001")
    doc.upload()
    return doc

@pytest.fixture
def assessor():
    return Assessor("ASSR-001", "Prof Mokoena", "mokoena@uni.ac.za", "CS", "PhD")

@pytest.fixture
def academic_module():
    return AcademicModule("CS301", "Data Structures", 16, "Engineering", 6)

@pytest.fixture
def assessment_report():
    report = AssessmentReport("RPT-001", "APP-001", "ASSR-001")
    report.generate_report("Approve", "Strong evidence.")
    return report

@pytest.fixture
def notification():
    n = Notification("N001", "Your application was received.", "STU-001", "email")
    n.send()
    return n


# ════════════════════════════════════════════════════════════════════════════════
# 1. InMemoryStudentRepository
# ════════════════════════════════════════════════════════════════════════════════

class TestInMemoryStudentRepository:
    def setup_method(self):
        self.repo = InMemoryStudentRepository()

    def test_save_and_find_by_id(self, student):
        self.repo.save(student)
        found = self.repo.find_by_id("STU-001")
        assert found is student

    def test_find_by_id_returns_none_when_missing(self):
        assert self.repo.find_by_id("GHOST") is None

    def test_find_all_returns_all_students(self, student, student2):
        self.repo.save(student)
        self.repo.save(student2)
        assert len(self.repo.find_all()) == 2

    def test_delete_existing_returns_true(self, student):
        self.repo.save(student)
        result = self.repo.delete("STU-001")
        assert result is True
        assert self.repo.find_by_id("STU-001") is None

    def test_delete_missing_returns_false(self):
        assert self.repo.delete("GHOST") is False

    def test_count(self, student, student2):
        assert self.repo.count() == 0
        self.repo.save(student)
        self.repo.save(student2)
        assert self.repo.count() == 2

    def test_exists(self, student):
        assert self.repo.exists("STU-001") is False
        self.repo.save(student)
        assert self.repo.exists("STU-001") is True

    def test_find_by_email(self, student):
        self.repo.save(student)
        found = self.repo.find_by_email("thabo@test.com")
        assert found is student

    def test_find_by_email_returns_none_when_missing(self):
        assert self.repo.find_by_email("unknown@test.com") is None

    def test_find_by_status(self, student, student2):
        self.repo.save(student)
        student2.status = "Suspended"
        self.repo.save(student2)
        active = self.repo.find_by_status("Active")
        suspended = self.repo.find_by_status("Suspended")
        assert len(active) == 1
        assert len(suspended) == 1

    def test_save_is_upsert(self, student):
        self.repo.save(student)
        student._Student__full_name = "Thabo Updated"
        self.repo.save(student)
        assert self.repo.count() == 1
        assert self.repo.find_by_id("STU-001").full_name == "Thabo Updated"


# ════════════════════════════════════════════════════════════════════════════════
# 2. InMemoryRPLApplicationRepository
# ════════════════════════════════════════════════════════════════════════════════

class TestInMemoryRPLApplicationRepository:
    def setup_method(self):
        self.repo = InMemoryRPLApplicationRepository()

    def test_save_and_find_by_id(self, submitted_application):
        self.repo.save(submitted_application)
        found = self.repo.find_by_id("APP-001")
        assert found is submitted_application

    def test_find_all(self, submitted_application):
        self.repo.save(submitted_application)
        assert len(self.repo.find_all()) == 1

    def test_delete(self, submitted_application):
        self.repo.save(submitted_application)
        self.repo.delete("APP-001")
        assert self.repo.find_by_id("APP-001") is None

    def test_find_by_student_id(self, submitted_application):
        self.repo.save(submitted_application)
        results = self.repo.find_by_student_id("STU-001")
        assert len(results) == 1

    def test_find_by_status_pending(self, submitted_application):
        self.repo.save(submitted_application)
        pending = self.repo.find_by_status("Pending")
        assert len(pending) == 1

    def test_find_active_by_student(self, submitted_application):
        self.repo.save(submitted_application)
        active = self.repo.find_active_by_student("STU-001")
        assert len(active) == 1

    def test_find_active_excludes_withdrawn(self):
        app = RPLApplication("APP-W", "STU-001")
        mr = ModuleRequest("MR-W", "CS101", "Intro", 12)
        app.add_module_request(mr)
        app.submit()
        app.withdraw()
        self.repo.save(app)
        active = self.repo.find_active_by_student("STU-001")
        assert len(active) == 0

    def test_find_by_student_id_wrong_student(self, submitted_application):
        self.repo.save(submitted_application)
        assert self.repo.find_by_student_id("STU-999") == []

    def test_count_and_exists(self, submitted_application):
        assert self.repo.count() == 0
        self.repo.save(submitted_application)
        assert self.repo.count() == 1
        assert self.repo.exists("APP-001") is True


# ════════════════════════════════════════════════════════════════════════════════
# 3. InMemoryModuleRequestRepository
# ════════════════════════════════════════════════════════════════════════════════

class TestInMemoryModuleRequestRepository:
    def setup_method(self):
        self.repo = InMemoryModuleRequestRepository()

    def test_save_and_find_by_id(self, module_request):
        self.repo.save(module_request, "APP-001")
        found = self.repo.find_by_id("MR-001")
        assert found is module_request

    def test_find_by_application_id(self, module_request):
        self.repo.save(module_request, "APP-001")
        results = self.repo.find_by_application_id("APP-001")
        assert len(results) == 1

    def test_find_by_module_code(self, module_request):
        self.repo.save(module_request, "APP-001")
        results = self.repo.find_by_module_code("CS301")
        assert len(results) == 1

    def test_find_by_module_code_no_match(self, module_request):
        self.repo.save(module_request)
        assert self.repo.find_by_module_code("XYZ999") == []

    def test_find_by_status(self, module_request):
        self.repo.save(module_request)
        pending = self.repo.find_by_status("Pending")
        assert len(pending) == 1

    def test_delete(self, module_request):
        self.repo.save(module_request)
        self.repo.delete("MR-001")
        assert self.repo.find_by_id("MR-001") is None

    def test_count(self, module_request):
        assert self.repo.count() == 0
        self.repo.save(module_request)
        assert self.repo.count() == 1


# ════════════════════════════════════════════════════════════════════════════════
# 4. InMemoryEvidenceDocumentRepository
# ════════════════════════════════════════════════════════════════════════════════

class TestInMemoryEvidenceDocumentRepository:
    def setup_method(self):
        self.repo = InMemoryEvidenceDocumentRepository()

    def test_save_and_find_by_id(self, evidence_document):
        self.repo.save(evidence_document, "MR-001")
        found = self.repo.find_by_id("D001")
        assert found is evidence_document

    def test_find_by_module_request_id(self, evidence_document):
        self.repo.save(evidence_document, "MR-001")
        results = self.repo.find_by_module_request_id("MR-001")
        assert len(results) == 1

    def test_find_by_verification_status(self, evidence_document):
        self.repo.save(evidence_document)
        results = self.repo.find_by_verification_status("Uploaded")
        assert len(results) == 1

    def test_find_verified_documents(self, evidence_document):
        evidence_document.verify()
        self.repo.save(evidence_document)
        assert len(self.repo.find_by_verification_status("Verified")) == 1
        assert len(self.repo.find_by_verification_status("Uploaded")) == 0

    def test_delete(self, evidence_document):
        self.repo.save(evidence_document)
        self.repo.delete("D001")
        assert self.repo.find_by_id("D001") is None


# ════════════════════════════════════════════════════════════════════════════════
# 5. InMemoryAssessorRepository
# ════════════════════════════════════════════════════════════════════════════════

class TestInMemoryAssessorRepository:
    def setup_method(self):
        self.repo = InMemoryAssessorRepository()

    def test_save_and_find_by_id(self, assessor):
        self.repo.save(assessor)
        found = self.repo.find_by_id("ASSR-001")
        assert found is assessor

    def test_find_by_department(self, assessor):
        self.repo.save(assessor)
        results = self.repo.find_by_department("CS")
        assert len(results) == 1
        assert self.repo.find_by_department("Physics") == []

    def test_find_available(self, assessor):
        self.repo.save(assessor)
        assert len(self.repo.find_available()) == 1
        assessor.availability_status = "OnLeave"
        self.repo.save(assessor)
        assert len(self.repo.find_available()) == 0

    def test_delete_and_count(self, assessor):
        self.repo.save(assessor)
        assert self.repo.count() == 1
        self.repo.delete("ASSR-001")
        assert self.repo.count() == 0


# ════════════════════════════════════════════════════════════════════════════════
# 6. InMemoryAcademicModuleRepository
# ════════════════════════════════════════════════════════════════════════════════

class TestInMemoryAcademicModuleRepository:
    def setup_method(self):
        self.repo = InMemoryAcademicModuleRepository()

    def test_save_and_find_by_id(self, academic_module):
        self.repo.save(academic_module)
        found = self.repo.find_by_id("CS301")
        assert found is academic_module

    def test_find_by_faculty(self, academic_module):
        self.repo.save(academic_module)
        results = self.repo.find_by_faculty("Engineering")
        assert len(results) == 1

    def test_find_active(self, academic_module):
        self.repo.save(academic_module)
        assert len(self.repo.find_active()) == 1
        academic_module.deactivate_module()
        self.repo.save(academic_module)
        assert len(self.repo.find_active()) == 0

    def test_find_by_nqf_level(self, academic_module):
        self.repo.save(academic_module)
        assert len(self.repo.find_by_nqf_level(6)) == 1
        assert len(self.repo.find_by_nqf_level(7)) == 0

    def test_exists(self, academic_module):
        assert self.repo.exists("CS301") is False
        self.repo.save(academic_module)
        assert self.repo.exists("CS301") is True


# ════════════════════════════════════════════════════════════════════════════════
# 7. InMemoryAssessmentReportRepository
# ════════════════════════════════════════════════════════════════════════════════

class TestInMemoryAssessmentReportRepository:
    def setup_method(self):
        self.repo = InMemoryAssessmentReportRepository()

    def test_save_and_find_by_id(self, assessment_report):
        self.repo.save(assessment_report)
        found = self.repo.find_by_id("RPT-001")
        assert found is assessment_report

    def test_find_by_application_id(self, assessment_report):
        self.repo.save(assessment_report)
        found = self.repo.find_by_application_id("APP-001")
        assert found is assessment_report

    def test_find_by_application_id_returns_none_when_missing(self):
        assert self.repo.find_by_application_id("GHOST") is None

    def test_find_by_assessor_id(self, assessment_report):
        self.repo.save(assessment_report)
        results = self.repo.find_by_assessor_id("ASSR-001")
        assert len(results) == 1

    def test_delete(self, assessment_report):
        self.repo.save(assessment_report)
        result = self.repo.delete("RPT-001")
        assert result is True
        assert self.repo.find_by_id("RPT-001") is None


# ════════════════════════════════════════════════════════════════════════════════
# 8. InMemoryNotificationRepository
# ════════════════════════════════════════════════════════════════════════════════

class TestInMemoryNotificationRepository:
    def setup_method(self):
        self.repo = InMemoryNotificationRepository()

    def test_save_and_find_by_id(self, notification):
        self.repo.save(notification)
        found = self.repo.find_by_id("N001")
        assert found is notification

    def test_find_by_recipient_id(self, notification):
        self.repo.save(notification)
        results = self.repo.find_by_recipient_id("STU-001")
        assert len(results) == 1

    def test_find_unread_by_recipient(self, notification):
        self.repo.save(notification)
        unread = self.repo.find_unread_by_recipient("STU-001")
        assert len(unread) == 1
        notification.mark_as_read()
        self.repo.save(notification)
        assert len(self.repo.find_unread_by_recipient("STU-001")) == 0

    def test_find_by_wrong_recipient(self, notification):
        self.repo.save(notification)
        assert self.repo.find_by_recipient_id("STU-999") == []


# ════════════════════════════════════════════════════════════════════════════════
# 9. Filesystem Repository Tests
# ════════════════════════════════════════════════════════════════════════════════

class TestFileSystemStudentRepository:
    def setup_method(self):
        self.tmp = tempfile.mktemp(suffix=".json")
        self.repo = FileSystemStudentRepository(file_path=self.tmp)

    def teardown_method(self):
        if os.path.exists(self.tmp):
            os.remove(self.tmp)

    def test_save_persists_to_file(self, student):
        self.repo.save(student)
        with open(self.tmp) as f:
            data = json.load(f)
        assert "STU-001" in data

    def test_find_by_id_reads_from_file(self, student):
        self.repo.save(student)
        found = self.repo.find_by_id("STU-001")
        assert found.student_id == "STU-001"
        assert found.full_name == "Thabo Nkosi"

    def test_find_by_id_returns_none_when_missing(self):
        assert self.repo.find_by_id("GHOST") is None

    def test_delete_removes_from_file(self, student):
        self.repo.save(student)
        result = self.repo.delete("STU-001")
        assert result is True
        assert self.repo.find_by_id("STU-001") is None

    def test_delete_missing_returns_false(self):
        assert self.repo.delete("GHOST") is False

    def test_count(self, student, student2):
        assert self.repo.count() == 0
        self.repo.save(student)
        self.repo.save(student2)
        assert self.repo.count() == 2

    def test_exists(self, student):
        assert self.repo.exists("STU-001") is False
        self.repo.save(student)
        assert self.repo.exists("STU-001") is True

    def test_find_by_email(self, student):
        self.repo.save(student)
        found = self.repo.find_by_email("thabo@test.com")
        assert found is not None
        assert found.email == "thabo@test.com"

    def test_find_by_email_missing_returns_none(self):
        assert self.repo.find_by_email("nobody@test.com") is None

    def test_find_by_status(self, student, student2):
        self.repo.save(student)
        student2.status = "Suspended"
        self.repo.save(student2)
        assert len(self.repo.find_by_status("Active")) == 1
        assert len(self.repo.find_by_status("Suspended")) == 1

    def test_profile_data_persisted(self, student):
        student.update_profile({"qualification": "BSc CS", "institution": "Wits"})
        self.repo.save(student)
        found = self.repo.find_by_id("STU-001")
        assert "BSc CS" in found.profile.qualifications

    def test_persistence_across_instances(self, student):
        """Data written by one instance is readable by another (different object)."""
        self.repo.save(student)
        new_repo = FileSystemStudentRepository(file_path=self.tmp)
        found = new_repo.find_by_id("STU-001")
        assert found is not None
        assert found.full_name == "Thabo Nkosi"


class TestFileSystemApplicationRepository:
    def setup_method(self):
        self.tmp = tempfile.mktemp(suffix=".json")
        self.repo = FileSystemRPLApplicationRepository(file_path=self.tmp)

    def teardown_method(self):
        if os.path.exists(self.tmp):
            os.remove(self.tmp)

    def test_save_and_find(self, submitted_application):
        self.repo.save(submitted_application)
        found = self.repo.find_by_id("APP-001")
        assert found is not None
        assert found.application_id == "APP-001"

    def test_find_by_student_id(self, submitted_application):
        self.repo.save(submitted_application)
        results = self.repo.find_by_student_id("STU-001")
        assert len(results) == 1

    def test_find_active_by_student(self, submitted_application):
        self.repo.save(submitted_application)
        active = self.repo.find_active_by_student("STU-001")
        assert len(active) == 1

    def test_module_requests_persisted(self, submitted_application):
        self.repo.save(submitted_application)
        found = self.repo.find_by_id("APP-001")
        assert len(found.module_requests) == 1
        assert found.module_requests[0].module_code == "CS301"

    def test_delete(self, submitted_application):
        self.repo.save(submitted_application)
        self.repo.delete("APP-001")
        assert self.repo.find_by_id("APP-001") is None


# ════════════════════════════════════════════════════════════════════════════════
# 10. Repository Factory Tests
# ════════════════════════════════════════════════════════════════════════════════

class TestRepositoryFactory:
    def test_get_student_memory_repo(self):
        repo = RepositoryFactory.get_student_repository("memory")
        assert isinstance(repo, InMemoryStudentRepository)

    def test_get_student_filesystem_repo(self):
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            path = f.name
        try:
            repo = RepositoryFactory.get_student_repository(
                "filesystem", file_path=path
            )
            assert isinstance(repo, FileSystemStudentRepository)
        finally:
            os.unlink(path)

    def test_get_application_memory_repo(self):
        repo = RepositoryFactory.get_application_repository("memory")
        assert isinstance(repo, InMemoryRPLApplicationRepository)

    def test_invalid_storage_type_raises(self):
        with pytest.raises(ValueError, match="Unknown storage type"):
            RepositoryFactory.get_student_repository("redis")

    def test_get_assessor_memory_repo(self):
        repo = RepositoryFactory.get_assessor_repository("memory")
        assert isinstance(repo, InMemoryAssessorRepository)

    def test_get_academic_module_memory_repo(self):
        repo = RepositoryFactory.get_academic_module_repository("memory")
        assert isinstance(repo, InMemoryAcademicModuleRepository)

    def test_get_notification_memory_repo(self):
        repo = RepositoryFactory.get_notification_repository("memory")
        assert isinstance(repo, InMemoryNotificationRepository)

    def test_each_call_returns_new_instance(self):
        """Factory creates a fresh instance each call (not singleton)."""
        r1 = RepositoryFactory.get_student_repository("memory")
        r2 = RepositoryFactory.get_student_repository("memory")
        assert r1 is not r2


# ════════════════════════════════════════════════════════════════════════════════
# 11. Dependency Injection Container Tests
# ════════════════════════════════════════════════════════════════════════════════

class TestDIContainer:
    def setup_method(self):
        self.container = RPLServiceContainer(storage_type="memory")

    def test_container_creates_all_repos(self):
        assert self.container.student_repo is not None
        assert self.container.application_repo is not None
        assert self.container.module_request_repo is not None
        assert self.container.evidence_repo is not None
        assert self.container.assessor_repo is not None
        assert self.container.academic_module_repo is not None
        assert self.container.report_repo is not None
        assert self.container.notification_repo is not None

    def test_container_creates_services(self):
        assert self.container.application_service is not None
        assert self.container.assessor_service is not None

    def test_application_service_register_student(self, student):
        svc = self.container.application_service
        svc.register_student(student)
        found = self.container.student_repo.find_by_id("STU-001")
        assert found is student

    def test_application_service_submit_application(self, student, application):
        svc = self.container.application_service
        svc.register_student(student)
        result = svc.submit_new_application(application)
        assert result is True
        assert self.container.application_repo.exists("APP-001")

    def test_application_service_get_student_applications(self, student, application):
        svc = self.container.application_service
        svc.register_student(student)
        svc.submit_new_application(application)
        apps = svc.get_student_applications("STU-001")
        assert len(apps) == 1

    def test_application_service_get_active_applications(self, student, application):
        svc = self.container.application_service
        svc.register_student(student)
        svc.submit_new_application(application)
        active = svc.get_active_applications("STU-001")
        assert len(active) == 1

    def test_application_service_withdraw(self, student, application):
        svc = self.container.application_service
        svc.register_student(student)
        svc.submit_new_application(application)
        result = svc.withdraw_application("APP-001")
        assert result is True
        assert self.container.application_repo.find_by_id("APP-001").status == "Withdrawn"

    def test_application_service_withdraw_not_found_raises(self):
        svc = self.container.application_service
        with pytest.raises(ValueError, match="not found"):
            svc.withdraw_application("GHOST")

    def test_assessor_service_register_assessor(self, assessor):
        svc = self.container.assessor_service
        svc.register_assessor(assessor)
        found = self.container.assessor_repo.find_by_id("ASSR-001")
        assert found is assessor

    def test_assessor_service_get_available(self, assessor):
        svc = self.container.assessor_service
        svc.register_assessor(assessor)
        available = svc.get_available_assessors()
        assert len(available) == 1

    def test_assessor_service_write_report(self, assessor, submitted_application):
        self.container.assessor_repo.save(assessor)
        self.container.application_repo.save(submitted_application)
        svc = self.container.assessor_service
        report = svc.write_report(
            "ASSR-001", "APP-001", "Approve", "Strong evidence."
        )
        assert report is not None
        assert self.container.report_repo.exists(report.report_id)

    def test_different_containers_have_independent_storage(self, student):
        container_a = RPLServiceContainer(storage_type="memory")
        container_b = RPLServiceContainer(storage_type="memory")
        container_a.student_repo.save(student)
        # container_b should have its own empty storage
        assert container_b.student_repo.find_by_id("STU-001") is None
