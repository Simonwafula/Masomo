# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Masomo is an adaptive learning platform for Kenyan students (CBC/8-4-4 curricula). It diagnoses knowledge gaps, generates personalized learning paths, and tracks mastery through a knowledge graph of concepts and prerequisites.

## Tech Stack

- **Backend**: FastAPI + SQLAlchemy + Alembic + PostgreSQL
- **Frontend**: Next.js 14 (App Router) + Tailwind CSS + TypeScript
- **Auth**: JWT tokens (access + refresh)
- **Testing**: pytest (backend), Jest (frontend)
- **Containerization**: Docker Compose

## Common Commands

### Backend (from /backend)
```bash
# Run server
uvicorn app.main:app --reload

# Run migrations
alembic upgrade head

# Create new migration
alembic revision --autogenerate -m "description"

# Run tests
pytest

# Run tests with coverage
pytest --cov=app

# Seed database
python seed.py

# Lint
ruff check .
```

### Frontend (from /frontend)
```bash
# Dev server
npm run dev

# Build
npm run build

# Lint
npm run lint
```

### Docker
```bash
# Start all services
docker compose up --build

# Just database
docker compose up db
```

## Architecture

### Data Model (Knowledge Graph)
```
Curriculum → Subject → Grade → Strand → Substrand → Concept
                                                       ↓
                                            ConceptPrerequisite (graph edges)
```

### Learning Engine (backend/app/services/learning_engine.py)
Core algorithms:
1. **Diagnostic Selection**: Adaptive question selection based on performance
2. **Mastery Update**: `mastery += base_delta * (0.5 + difficulty/10)` for correct, subtract for incorrect
3. **Path Generation**: Topological sort of weak concepts + prerequisites
4. **Next Activity**: Rule-based recommendation (lesson → practice → retest)

### Key Files
- `backend/app/services/learning_engine.py` - Core learning algorithms
- `backend/app/api/v1/endpoints/learning.py` - Learning API endpoints
- `backend/app/models/` - SQLAlchemy models
- `frontend/src/lib/api.ts` - API client
- `frontend/src/lib/store.ts` - Zustand state stores

## API Structure

All endpoints prefixed with `/api/v1/`:
- `/auth/*` - Authentication (login, register, refresh)
- `/users/*` - User profiles
- `/curriculum/*` - CRUD for curriculum entities
- `/content/*` - Lessons and questions
- `/learning/*` - Diagnostic, practice, mastery tracking
- `/classes/*` - Teacher class management
- `/analytics/*` - Progress and statistics

## Database

PostgreSQL with these main entity groups:
1. **Users**: users, student_profiles, teacher_profiles, parent_profiles
2. **Curriculum**: curricula, subjects, grades, strands, substrands, concepts, concept_prerequisites
3. **Content**: lessons, questions, question_concepts
4. **Learning**: assessments, assessment_items, attempts, masteries
5. **Classes**: classes, class_members

## Testing

Backend tests are in `backend/tests/`:
- `conftest.py` - Fixtures (uses SQLite for speed)
- `test_learning_engine.py` - Unit tests for mastery calculation, path generation

Run with: `cd backend && pytest`

## Environment Variables

Key variables (see `.env.example`):
- `DATABASE_URL` - PostgreSQL connection string
- `SECRET_KEY` - JWT signing key
- `NEXT_PUBLIC_API_URL` - Backend URL for frontend

## Seed Data

`backend/seed.py` creates demo data:
- CBC curriculum with Math Grade 7
- 12 concepts with prerequisites
- 8 lessons, 100+ questions
- Demo users: admin/teacher/student @masomo.co.ke (password: role + "123")

## Project Tracking

See `agent-work.md` for detailed TODO lists and development status.
