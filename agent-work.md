# Masomo - Adaptive Learning App: Agent Work Plan

## Overview

**Masomo** (Swahili for "lessons/studies") is an adaptive learning platform designed to:
- Diagnose student knowledge gaps via adaptive testing
- Map gaps to prerequisite micro-skills using a knowledge graph
- Deliver micro-lessons and guided practice
- Re-test for mastery and adjust learning paths
- Provide Teacher + Parent visibility
- Support Kenya-first curricula (CBC, 8-4-4) with global extensibility

## Tech Stack (Chosen)

| Layer | Technology | Rationale |
|-------|------------|-----------|
| Backend | FastAPI + SQLAlchemy + Alembic | Async, fast, great for APIs |
| Database | PostgreSQL | Relational + supports graph queries |
| Frontend | Next.js 14 (App Router) | SSR, good DX, React ecosystem |
| Auth | JWT (access + refresh tokens) | Stateless, simple |
| Admin | Built into Next.js frontend | Single codebase |
| Containerization | Docker + Docker Compose | Local dev parity |
| Testing | pytest (backend), Jest + RTL (frontend) | Standard choices |

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                        FRONTEND (Next.js)                        │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────────────┐ │
│  │ Student  │  │ Teacher  │  │  Parent  │  │  Admin/Content   │ │
│  │   App    │  │   Lite   │  │   Mode   │  │     System       │ │
│  └──────────┘  └──────────┘  └──────────┘  └──────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
                              │ REST API
┌─────────────────────────────────────────────────────────────────┐
│                      BACKEND (FastAPI)                           │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌───────────┐  │
│  │    Auth    │  │ Curriculum │  │  Learning  │  │ Analytics │  │
│  │   Module   │  │   Graph    │  │   Engine   │  │  Engine   │  │
│  └────────────┘  └────────────┘  └────────────┘  └───────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────────┐
│                     DATABASE (PostgreSQL)                        │
│  Users │ Curriculum Graph │ Content │ Learning Data │ Analytics │
└─────────────────────────────────────────────────────────────────┘
```

---

## MVP NOW vs LATER

### MVP NOW (v0.1) ✅ IMPLEMENTED
- Student auth, onboarding, dashboard
- Diagnostic test with adaptive selection
- Weakness mapping with prerequisite tracing
- Learning path generation
- Micro-lesson viewer
- Practice sets with feedback
- Retest/mastery check
- Progress tracking
- Admin: Curriculum CRUD, Lesson CRUD, Question CRUD + bulk import
- Teacher Lite: Class creation, weakness heatmap
- Seed data: CBC Math Grade 7

### LATER (v1/v2)
- Parent mode with WhatsApp/SMS integration
- Mobile apps (React Native)
- AI-powered recommendations (ML model)
- Gamification (points, badges, streaks)
- Offline mode
- Video lessons
- Collaborative features
- Multi-language content (Kiswahili translations)
- Payment/subscription system
- Advanced analytics dashboard

---

## Risks & Assumptions

| Risk | Mitigation |
|------|------------|
| Curriculum data accuracy | Use official CBC documents, allow admin verification |
| Question quality | Require review workflow, difficulty calibration |
| Performance with large graphs | Index prerequisites, cache paths |
| Scope creep | Strict MVP boundary, defer to LATER section |

**Assumptions:**
- Single-tenant MVP (one deployment)
- English-only content in MVP (language field exists for future)
- Web-first (mobile deferred)

---

## TODO Checklist

### INFRASTRUCTURE / DEVOPS (INFRA)

| ID | Description | Acceptance Criteria | Status | Owner | Files Changed |
|----|-------------|---------------------|--------|-------|---------------|
| INFRA-001 | Create project directory structure | Backend, frontend, docker folders exist | [x] Done | Agent | backend/, frontend/, data/ |
| INFRA-002 | Set up Docker Compose for local dev | `docker compose up` starts all services | [x] Done | Agent | docker-compose.yml |
| INFRA-003 | Configure PostgreSQL container | DB accessible, persists data | [x] Done | Agent | docker-compose.yml |
| INFRA-004 | Set up Alembic for migrations | `alembic upgrade head` works | [x] Done | Agent | backend/alembic/ |
| INFRA-005 | Create environment variables template | .env.example with all required vars | [x] Done | Agent | .env.example |
| INFRA-006 | Set up basic CI (GitHub Actions) | Lint + tests run on push | [ ] Todo | Agent | |
| INFRA-007 | Create seed data script | `python seed.py` populates demo data | [x] Done | Agent | backend/seed.py |

### BACKEND CORE (BE)

| ID | Description | Acceptance Criteria | Status | Owner | Files Changed |
|----|-------------|---------------------|--------|-------|---------------|
| BE-001 | Initialize FastAPI project structure | Main app runs, health endpoint works | [x] Done | Agent | backend/app/main.py |
| BE-002 | Set up SQLAlchemy models - Users | User, StudentProfile, TeacherProfile, ParentProfile tables | [x] Done | Agent | backend/app/models/user.py |
| BE-003 | Set up SQLAlchemy models - Curriculum | Curricula, Subjects, Grades, Strands, Substrands, Concepts, ConceptPrerequisites | [x] Done | Agent | backend/app/models/curriculum.py |
| BE-004 | Set up SQLAlchemy models - Content | Lessons, Questions, QuestionConcepts | [x] Done | Agent | backend/app/models/content.py |
| BE-005 | Set up SQLAlchemy models - Learning | Assessments, AssessmentItems, Attempts, Mastery | [x] Done | Agent | backend/app/models/learning.py |
| BE-006 | Set up SQLAlchemy models - Classes | Classes, ClassMembers | [x] Done | Agent | backend/app/models/classes.py |
| BE-007 | Create initial Alembic migration | All tables created in DB | [x] Done | Agent | backend/alembic/versions/001_initial_schema.py |
| BE-008 | Implement JWT auth (register/login) | Tokens issued, validated, refreshed | [x] Done | Agent | backend/app/api/v1/endpoints/auth.py |
| BE-009 | Implement role-based authorization | Endpoints check user roles | [x] Done | Agent | backend/app/api/deps.py |
| BE-010 | Implement password hashing | Passwords stored securely with bcrypt | [x] Done | Agent | backend/app/core/security.py |

### BACKEND API - CURRICULUM (BE-CURR)

| ID | Description | Acceptance Criteria | Status | Owner | Files Changed |
|----|-------------|---------------------|--------|-------|---------------|
| BE-CURR-001 | CRUD endpoints for Curricula | Create, Read, Update, Delete curricula | [x] Done | Agent | backend/app/api/v1/endpoints/curriculum.py |
| BE-CURR-002 | CRUD endpoints for Subjects | CRUD with curriculum_id filter | [x] Done | Agent | curriculum.py |
| BE-CURR-003 | CRUD endpoints for Grades | CRUD operations | [x] Done | Agent | curriculum.py |
| BE-CURR-004 | CRUD endpoints for Strands | CRUD with subject/grade filter | [x] Done | Agent | curriculum.py |
| BE-CURR-005 | CRUD endpoints for Substrands | CRUD with strand filter | [x] Done | Agent | curriculum.py |
| BE-CURR-006 | CRUD endpoints for Concepts | CRUD with substrand filter | [x] Done | Agent | curriculum.py |
| BE-CURR-007 | Concept prerequisites management | Add/remove prerequisite edges | [x] Done | Agent | curriculum.py |
| BE-CURR-008 | Get concept with prerequisites tree | Returns concept + all prereqs recursively | [x] Done | Agent | curriculum.py |

### BACKEND API - CONTENT (BE-CONT)

| ID | Description | Acceptance Criteria | Status | Owner | Files Changed |
|----|-------------|---------------------|--------|-------|---------------|
| BE-CONT-001 | CRUD endpoints for Lessons | Create, Read, Update, Delete with concept link | [x] Done | Agent | backend/app/api/v1/endpoints/content.py |
| BE-CONT-002 | Lesson publish workflow | Draft → Published status transitions | [x] Done | Agent | content.py |
| BE-CONT-003 | CRUD endpoints for Questions | Full CRUD with all fields | [x] Done | Agent | content.py |
| BE-CONT-004 | Question-concept tagging | Link questions to 1-3 concepts | [x] Done | Agent | content.py |
| BE-CONT-005 | Bulk import questions (CSV) | Upload CSV, validate, create questions | [x] Done | Agent | content.py |
| BE-CONT-006 | Bulk import questions (JSON) | Upload JSON, validate, create questions | [x] Done | Agent | content.py |
| BE-CONT-007 | Question difficulty rating | Store and update difficulty (1-10) | [x] Done | Agent | content.py |
| BE-CONT-008 | Content validation | Required fields enforced | [x] Done | Agent | content.py |

### BACKEND API - LEARNING ENGINE (BE-LEARN)

| ID | Description | Acceptance Criteria | Status | Owner | Files Changed |
|----|-------------|---------------------|--------|-------|---------------|
| BE-LEARN-001 | Diagnostic assessment creation | Generate 15-30 question diagnostic | [x] Done | Agent | backend/app/services/learning_engine.py |
| BE-LEARN-002 | Adaptive question selection | Step up/down difficulty based on performance | [x] Done | Agent | learning_engine.py |
| BE-LEARN-003 | Submit answer endpoint | Record attempt, return feedback | [x] Done | Agent | backend/app/api/v1/endpoints/learning.py |
| BE-LEARN-004 | "I don't know" handling | Record as incorrect, adjust difficulty | [x] Done | Agent | learning.py |
| BE-LEARN-005 | Mastery score calculation | Update mastery with difficulty-weighted delta | [x] Done | Agent | learning_engine.py |
| BE-LEARN-006 | Confidence score calculation | Track consistency of performance | [x] Done | Agent | learning_engine.py |
| BE-LEARN-007 | Weakness map generation | Identify weak concepts from diagnostic | [x] Done | Agent | learning_engine.py |
| BE-LEARN-008 | Prerequisite expansion | Recursively find all prereqs for weak concepts | [x] Done | Agent | learning_engine.py |
| BE-LEARN-009 | Learning path generation | Topological sort of concepts to learn | [x] Done | Agent | learning_engine.py |
| BE-LEARN-010 | Practice set generation | 5-10 questions for a concept | [x] Done | Agent | learning_engine.py |
| BE-LEARN-011 | Retest/mastery check | Short quiz to verify mastery | [x] Done | Agent | learning_engine.py |
| BE-LEARN-012 | Next activity recommendation | Rule-based next step suggestion | [x] Done | Agent | learning_engine.py |

### BACKEND API - ANALYTICS (BE-ANAL)

| ID | Description | Acceptance Criteria | Status | Owner | Files Changed |
|----|-------------|---------------------|--------|-------|---------------|
| BE-ANAL-001 | Event/attempt logging | All attempts stored with timestamps | [x] Done | Agent | backend/app/api/v1/endpoints/analytics.py |
| BE-ANAL-002 | Student progress endpoint | Return mastery scores per concept | [x] Done | Agent | analytics.py |
| BE-ANAL-003 | Student history endpoint | Return attempt history | [x] Done | Agent | analytics.py |
| BE-ANAL-004 | Class aggregate endpoint | Aggregate weaknesses for teacher view | [x] Done | Agent | analytics.py |

### BACKEND API - CLASSES (BE-CLASS)

| ID | Description | Acceptance Criteria | Status | Owner | Files Changed |
|----|-------------|---------------------|--------|-------|---------------|
| BE-CLASS-001 | Create class endpoint | Teacher creates class with code | [x] Done | Agent | backend/app/api/v1/endpoints/classes.py |
| BE-CLASS-002 | Join class endpoint | Student joins via code | [x] Done | Agent | classes.py |
| BE-CLASS-003 | List class members | Teacher sees all students | [x] Done | Agent | classes.py |
| BE-CLASS-004 | Class weakness heatmap data | Aggregated concept weaknesses | [x] Done | Agent | classes.py |

### FRONTEND - CORE (FE)

| ID | Description | Acceptance Criteria | Status | Owner | Files Changed |
|----|-------------|---------------------|--------|-------|---------------|
| FE-001 | Initialize Next.js 14 project | App runs with App Router | [x] Done | Agent | frontend/package.json, next.config.js |
| FE-002 | Set up Tailwind CSS | Styling works | [x] Done | Agent | tailwind.config.ts, globals.css |
| FE-003 | Create API client service | Axios/fetch wrapper with auth | [x] Done | Agent | frontend/src/lib/api.ts |
| FE-004 | Implement auth context | Login state persisted | [x] Done | Agent | frontend/src/lib/store.ts |
| FE-005 | Login page | Email/password login works | [x] Done | Agent | frontend/src/app/login/page.tsx |
| FE-006 | Registration page | New user signup works | [x] Done | Agent | frontend/src/app/register/page.tsx |
| FE-007 | Protected route wrapper | Redirects unauthenticated users | [x] Done | Agent | store.ts, page.tsx |
| FE-008 | Role-based routing | Different dashboards per role | [x] Done | Agent | page.tsx |

### FRONTEND - STUDENT APP (FE-STU)

| ID | Description | Acceptance Criteria | Status | Owner | Files Changed |
|----|-------------|---------------------|--------|-------|---------------|
| FE-STU-001 | Student onboarding flow | Curriculum, grade, subjects selection | [~] Partial | Agent | Needs page |
| FE-STU-002 | Student dashboard | Today's plan, continue learning, mastery overview | [x] Done | Agent | frontend/src/app/student/dashboard/page.tsx |
| FE-STU-003 | Diagnostic test UI | Question display, answer selection, progress | [x] Done | Agent | frontend/src/app/student/diagnostic/page.tsx |
| FE-STU-004 | "I don't know" button | Visible option, sends correct request | [x] Done | Agent | diagnostic/page.tsx |
| FE-STU-005 | Results/weakness map view | Visual breakdown by strand/concept | [x] Done | Agent | diagnostic/page.tsx |
| FE-STU-006 | Learning path view | Stepper/tree of concepts to learn | [~] Partial | Agent | Dashboard shows path |
| FE-STU-007 | Micro-lesson viewer | Markdown rendering, examples shown | [x] Done | Agent | frontend/src/app/student/lesson/page.tsx |
| FE-STU-008 | Practice set UI | Questions with instant feedback | [x] Done | Agent | frontend/src/app/student/practice/page.tsx |
| FE-STU-009 | Retest UI | Short quiz interface | [x] Done | Agent | practice/page.tsx (retest=true) |
| FE-STU-010 | Progress/mastery view | Heatmap or list of concept mastery | [~] Partial | Agent | Dashboard sidebar |
| FE-STU-011 | Attempt history view | Past answers and performance | [ ] Todo | Agent | |

### FRONTEND - TEACHER LITE (FE-TEACH)

| ID | Description | Acceptance Criteria | Status | Owner | Files Changed |
|----|-------------|---------------------|--------|-------|---------------|
| FE-TEACH-001 | Teacher dashboard | Overview of classes | [ ] Todo | Agent | |
| FE-TEACH-002 | Create class UI | Form to create class, shows code | [ ] Todo | Agent | |
| FE-TEACH-003 | Class detail view | List of students | [ ] Todo | Agent | |
| FE-TEACH-004 | Class weakness heatmap | Visual of topic weaknesses | [ ] Todo | Agent | |
| FE-TEACH-005 | Export report (CSV) | Download class report | [ ] Todo | Agent | |

### FRONTEND - ADMIN (FE-ADMIN)

| ID | Description | Acceptance Criteria | Status | Owner | Files Changed |
|----|-------------|---------------------|--------|-------|---------------|
| FE-ADMIN-001 | Admin dashboard | Overview stats | [ ] Todo | Agent | |
| FE-ADMIN-002 | Curriculum manager UI | CRUD for all curriculum entities | [ ] Todo | Agent | |
| FE-ADMIN-003 | Prerequisite graph editor | Visual or form-based prereq management | [ ] Todo | Agent | |
| FE-ADMIN-004 | Lesson manager UI | Create/edit lessons with Markdown editor | [ ] Todo | Agent | |
| FE-ADMIN-005 | Lesson publish controls | Draft/Published toggle | [ ] Todo | Agent | |
| FE-ADMIN-006 | Question manager UI | CRUD for questions | [ ] Todo | Agent | |
| FE-ADMIN-007 | Question bulk import UI | CSV/JSON file upload | [ ] Todo | Agent | |
| FE-ADMIN-008 | Question-concept tagging UI | Multi-select concept tags | [ ] Todo | Agent | |

### DATA / SEED (DATA)

| ID | Description | Acceptance Criteria | Status | Owner | Files Changed |
|----|-------------|---------------------|--------|-------|---------------|
| DATA-001 | Create CBC Math Grade 7 curriculum structure | 2 strands, 4 substrands, 12 concepts | [x] Done | Agent | backend/seed.py |
| DATA-002 | Define prerequisite edges | Logical prereq relationships | [x] Done | Agent | seed.py |
| DATA-003 | Create lessons for 8+ concepts | Markdown content with examples | [x] Done | Agent | seed.py |
| DATA-004 | Create 100+ questions | Tagged to concepts, varied difficulty | [x] Done | Agent | seed.py (106 questions) |
| DATA-005 | Create demo users | Admin, teacher, student accounts | [x] Done | Agent | seed.py |
| DATA-006 | Create CSV import template | questions_template.csv in /data/templates | [x] Done | Agent | data/templates/questions_template.csv |
| DATA-007 | Create JSON import template | questions_template.json in /data/templates | [x] Done | Agent | data/templates/questions_template.json |

### TESTING / QA (QA)

| ID | Description | Acceptance Criteria | Status | Owner | Files Changed |
|----|-------------|---------------------|--------|-------|---------------|
| QA-001 | Unit test: mastery update function | Tests pass for various scenarios | [x] Done | Agent | backend/tests/test_learning_engine.py |
| QA-002 | Unit test: prerequisite expansion | Correctly finds all prereqs | [x] Done | Agent | test_learning_engine.py |
| QA-003 | Unit test: topological path ordering | Prereqs come before dependents | [x] Done | Agent | test_learning_engine.py |
| QA-004 | Integration test: diagnostic flow | Student completes diagnostic, gets path | [x] Done | Agent | test_learning_engine.py |
| QA-005 | Set up pytest configuration | pytest runs all backend tests | [x] Done | Agent | backend/pytest.ini |
| QA-006 | Set up frontend testing (Jest) | Jest runs component tests | [ ] Todo | Agent | |
| QA-007 | Add linting (ruff for Python) | No lint errors | [ ] Todo | Agent | |
| QA-008 | Add linting (ESLint for frontend) | No lint errors | [ ] Todo | Agent | |

### DOCUMENTATION (DOC)

| ID | Description | Acceptance Criteria | Status | Owner | Files Changed |
|----|-------------|---------------------|--------|-------|---------------|
| DOC-001 | Update README with setup instructions | `docker compose up` documented | [x] Done | Agent | README.md |
| DOC-002 | Document API endpoints | OpenAPI/Swagger available | [x] Done | Agent | FastAPI auto-generates |
| DOC-003 | Document data model | ER diagram or description | [x] Done | Agent | README.md, CLAUDE.md |
| DOC-004 | Update CLAUDE.md | Accurate project guidance | [x] Done | Agent | CLAUDE.md |

---

## Changelog / Daily Log

### 2026-01-18

**Session 1: Initial Setup and MVP Implementation**

- Created agent-work.md with comprehensive TODO plan
- Defined tech stack: FastAPI + SQLAlchemy + Next.js 14 + PostgreSQL
- Outlined MVP scope vs LATER features
- Created 70+ TODO items across all modules

**Implementation Progress:**
- ✅ INFRA-001 to INFRA-005, INFRA-007: Project structure, Docker Compose, Alembic, seed script
- ✅ BE-001 to BE-010: All backend core items (FastAPI, models, auth)
- ✅ BE-CURR-001 to BE-CURR-008: All curriculum CRUD endpoints
- ✅ BE-CONT-001 to BE-CONT-008: All content endpoints with bulk import
- ✅ BE-LEARN-001 to BE-LEARN-012: Full learning engine implemented
- ✅ BE-ANAL-001 to BE-ANAL-004: All analytics endpoints
- ✅ BE-CLASS-001 to BE-CLASS-004: All class management endpoints
- ✅ FE-001 to FE-008: Frontend core (Next.js, Tailwind, auth, routing)
- ✅ FE-STU-002 to FE-STU-009: Student dashboard, diagnostic, lesson, practice
- ✅ DATA-001 to DATA-007: Full seed data with 12 concepts, 106 questions, 8 lessons
- ✅ QA-001 to QA-005: Backend unit tests for learning engine
- ✅ DOC-001 to DOC-004: README, CLAUDE.md updated

**Summary:**
- Backend: 100% complete
- Frontend: ~70% complete (student app functional, teacher/admin UI pending)
- Testing: Backend tests complete, frontend tests pending
- Documentation: Complete

**Next Steps:**
- Frontend: Teacher dashboard, Admin UI
- CI/CD: GitHub Actions setup
- Linting: ruff + ESLint configuration

---

## Implementation Order (Recommended)

1. **Phase 1: Infrastructure** (INFRA-001 to INFRA-005) ✅ COMPLETE
2. **Phase 2: Backend Models & Auth** (BE-001 to BE-010) ✅ COMPLETE
3. **Phase 3: Backend Curriculum APIs** (BE-CURR-001 to BE-CURR-008) ✅ COMPLETE
4. **Phase 4: Backend Content APIs** (BE-CONT-001 to BE-CONT-008) ✅ COMPLETE
5. **Phase 5: Seed Data** (DATA-001 to DATA-007) ✅ COMPLETE
6. **Phase 6: Backend Learning Engine** (BE-LEARN-001 to BE-LEARN-012) ✅ COMPLETE
7. **Phase 7: Backend Analytics & Classes** (BE-ANAL, BE-CLASS) ✅ COMPLETE
8. **Phase 8: Frontend Core** (FE-001 to FE-008) ✅ COMPLETE
9. **Phase 9: Frontend Student App** (FE-STU-001 to FE-STU-011) ✅ 80% COMPLETE
10. **Phase 10: Frontend Admin** (FE-ADMIN-001 to FE-ADMIN-008) ⏳ PENDING
11. **Phase 11: Frontend Teacher** (FE-TEACH-001 to FE-TEACH-005) ⏳ PENDING
12. **Phase 12: Testing & QA** (QA-001 to QA-008) ✅ 60% COMPLETE
13. **Phase 13: Documentation** (DOC-001 to DOC-004) ✅ COMPLETE

---

## Files Created Summary

### Backend
- `backend/app/main.py` - FastAPI application entry point
- `backend/app/core/config.py` - Settings and configuration
- `backend/app/core/database.py` - SQLAlchemy setup
- `backend/app/core/security.py` - JWT and password hashing
- `backend/app/models/*.py` - SQLAlchemy models (5 files)
- `backend/app/schemas/*.py` - Pydantic schemas (5 files)
- `backend/app/api/deps.py` - Dependencies and auth
- `backend/app/api/v1/endpoints/*.py` - API endpoints (7 files)
- `backend/app/services/learning_engine.py` - Core learning algorithms
- `backend/alembic/` - Database migrations
- `backend/tests/` - Unit tests
- `backend/seed.py` - Database seeding script
- `backend/requirements.txt` - Python dependencies
- `backend/Dockerfile` - Container configuration

### Frontend
- `frontend/package.json` - Node dependencies
- `frontend/next.config.js` - Next.js configuration
- `frontend/tailwind.config.ts` - Tailwind CSS configuration
- `frontend/src/lib/api.ts` - API client
- `frontend/src/lib/store.ts` - Zustand state management
- `frontend/src/types/index.ts` - TypeScript types
- `frontend/src/app/layout.tsx` - Root layout
- `frontend/src/app/page.tsx` - Home redirect
- `frontend/src/app/login/page.tsx` - Login page
- `frontend/src/app/register/page.tsx` - Registration page
- `frontend/src/app/student/dashboard/page.tsx` - Student dashboard
- `frontend/src/app/student/diagnostic/page.tsx` - Diagnostic test
- `frontend/src/app/student/lesson/page.tsx` - Lesson viewer
- `frontend/src/app/student/practice/page.tsx` - Practice/retest

### Root
- `docker-compose.yml` - Docker Compose configuration
- `.env.example` - Environment template
- `README.md` - Project documentation
- `CLAUDE.md` - Claude Code guidance
- `agent-work.md` - This tracking document
- `data/templates/*.csv/json` - Import templates
