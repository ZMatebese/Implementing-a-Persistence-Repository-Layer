# RPL System — Recognition of Prior Learning
## Assignments 10 & 11: Class Implementation, Creational Patterns & Repository Layer

---

## Language: Python 3.12

Python was chosen for its clean OOP support (`abc` module for abstract base classes), native `dict` as HashMap equivalent, `threading` for Singleton safety, `copy` for Prototype cloning, and `pytest` for testing.

---

## Project Structure

```
rpl_system/
├── src/                              # Domain classes
│   ├── student.py                    # Student, StudentProfile
│   ├── module_request.py             # ModuleRequest, EvidenceDocument
│   ├── rpl_application.py            # RPLApplication, Notification
│   └── assessor.py                   # Assessor, Admin, AcademicModule,
│                                     # AssessmentReport, AssessmentPanel
│
├── creational_patterns/              # All 6 creational design patterns
│   ├── simple_factory.py
│   ├── factory_method.py
│   ├── abstract_factory.py
│   ├── builder.py
│   ├── prototype.py
│   └── singleton.py
│
├── repositories/                     # Repository layer
│   ├── interfaces.py                 # Generic + 8 entity-specific interfaces
│   ├── inmemory/
│   │   └── in_memory_repositories.py # HashMap implementations (all 8 entities)
│   ├── filesystem/
│   │   └── filesystem_repositories.py # JSON persistence (Student + Application)
│   └── database_stub/
│       └── database_repositories.py  # SQL stubs (future)
│
├── factories/
│   └── repository_factory.py         # Storage backend selection
│
├── di/
│   └── container.py                  # DI container + Service classes
│
├── tests/
│   ├── test_creational_patterns.py   # 89 tests (Assignment 10)
│   └── test_repositories.py         # 87 tests (Assignment 11)
│
├── README.md
└── CHANGELOG.md
```

---

## Running the Project

```bash
# Assignment 11 repository tests
pytest tests/test_repositories.py -v

# Assignment 10 pattern tests
pytest tests/test_creational_patterns.py -v

# All 176 tests
pytest tests/ -v

# Coverage report
pytest tests/test_repositories.py --cov=repositories --cov=factories --cov=di --cov-report=term-missing
```

---

## Repository Interface Design

Generic `Repository` interface defines 6 operations: `save`, `find_by_id`, `find_all`, `delete`, `count`, `exists`. Eight entity-specific interfaces extend it with domain queries:

| Interface | Domain Queries |
|---|---|
| `StudentRepository` | `find_by_email`, `find_by_status` |
| `RPLApplicationRepository` | `find_by_student_id`, `find_by_status`, `find_active_by_student` |
| `ModuleRequestRepository` | `find_by_application_id`, `find_by_module_code`, `find_by_status` |
| `EvidenceDocumentRepository` | `find_by_module_request_id`, `find_by_verification_status` |
| `AssessorRepository` | `find_by_department`, `find_available` |
| `AcademicModuleRepository` | `find_by_faculty`, `find_active`, `find_by_nqf_level` |
| `AssessmentReportRepository` | `find_by_application_id`, `find_by_assessor_id` |
| `NotificationRepository` | `find_by_recipient_id`, `find_unread_by_recipient` |

Generics avoid duplication. Entity-specific interfaces add domain queries without polluting the base contract.

---

## Storage Abstraction: Factory + DI

**RepositoryFactory** decides which backend to instantiate:
```python
repo = RepositoryFactory.get_student_repository("memory")      # tests
repo = RepositoryFactory.get_student_repository("filesystem")  # dev
repo = RepositoryFactory.get_student_repository("database")    # future prod
```

**RPLServiceContainer** (DI) manages lifetimes and wires repos into services — services only depend on interfaces, never concrete classes:
```python
container = RPLServiceContainer(storage_type="memory")   # tests
container = RPLServiceContainer(storage_type="filesystem") # production
svc = container.application_service  # same API regardless of backend
```

---

## Creational Patterns Rationale (Assignment 10)

| Pattern | RPL Use Case |
|---|---|
| Simple Factory | `RPLObjectFactory` — Notifications by channel, Applications by type |
| Factory Method | `EvidenceVerifier` hierarchy — correct processor per document type |
| Abstract Factory | `WebPortalFactory` / `MobilePortalFactory` — consistent UI families |
| Builder | `RPLApplicationBuilder` — fluent step-by-step application construction |
| Prototype | `ModuleRequestCache` — clone pre-configured module templates per applicant |
| Singleton | `DatabaseConnection` — thread-safe single connection pool |

---

## Test Results

| Assignment | Tests | Result |
|---|---|---|
| Assignment 10 — Creational Patterns | 89 | ✅ 89 passed |
| Assignment 11 — Repository Layer | 87 | ✅ 87 passed |
| **Total** | **176** | **✅ 176 passed** |
