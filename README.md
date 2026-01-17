# Masomo - Adaptive Learning Platform

Masomo (Swahili for "lessons/studies") is an adaptive learning platform designed to:
- Diagnose student knowledge gaps via adaptive testing
- Map gaps to prerequisite micro-skills using a knowledge graph
- Deliver micro-lessons and guided practice
- Re-test for mastery and adjust learning paths
- Provide Teacher + Parent visibility
- Support Kenya-first curricula (CBC, 8-4-4) with global extensibility

## Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | FastAPI + SQLAlchemy + Alembic |
| Database | PostgreSQL |
| Frontend | Next.js 14 (App Router) + Tailwind CSS |
| Auth | JWT (access + refresh tokens) |
| Containerization | Docker + Docker Compose |

## Quick Start

### Prerequisites

- Docker and Docker Compose
- Node.js 20+ (for local frontend development)
- Python 3.11+ (for local backend development)

### Running with Docker (Recommended)

```bash
# Clone the repository
git clone <repository-url>
cd Masomo

# Start all services
docker compose up --build

# Access the application
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### Running Locally

#### Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp ../.env.example .env

# Run database migrations
alembic upgrade head

# Seed the database
python seed.py

# Start the server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### Frontend

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

## Demo Accounts

After running the seed script, you can use these accounts:

| Role | Email | Password |
|------|-------|----------|
| Admin | admin@masomo.co.ke | admin123 |
| Teacher | teacher@masomo.co.ke | teacher123 |
| Student | student@masomo.co.ke | student123 |

## Project Structure

```
Masomo/
├── backend/
│   ├── app/
│   │   ├── api/v1/endpoints/   # API route handlers
│   │   ├── core/               # Config, database, security
│   │   ├── models/             # SQLAlchemy models
│   │   ├── schemas/            # Pydantic schemas
│   │   └── services/           # Business logic (learning engine)
│   ├── alembic/                # Database migrations
│   ├── tests/                  # Unit and integration tests
│   └── seed.py                 # Database seeding script
├── frontend/
│   └── src/
│       ├── app/                # Next.js pages (App Router)
│       ├── components/         # React components
│       ├── lib/                # API client, stores
│       └── types/              # TypeScript types
├── data/
│   └── templates/              # Import templates (CSV/JSON)
├── docker-compose.yml
└── agent-work.md               # Project tracking document
```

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

## Key Features

### Student Flow
1. **Onboarding**: Select curriculum, grade, subjects
2. **Diagnostic Test**: 15-30 adaptive questions to assess knowledge
3. **Weakness Map**: Visual breakdown of gaps by strand/concept
4. **Learning Path**: Ordered sequence of concepts (prerequisites first)
5. **Micro-lessons**: Markdown-based explanations with examples
6. **Practice Sets**: 5-10 questions with instant feedback
7. **Mastery Check**: Short quiz to verify concept mastery

### Teacher Features
- Create classes with join codes
- View class weakness heatmaps
- Export student progress reports

### Admin Features
- Curriculum management (subjects, grades, strands, concepts)
- Prerequisite graph management
- Lesson creation with Markdown editor
- Question bank with bulk import (CSV/JSON)

## API Documentation

Once the backend is running, access:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Running Tests

```bash
cd backend
pytest
```

## Seed Data

The seed script (`backend/seed.py`) creates:
- CBC curriculum with Mathematics Grade 7
- 2 strands, 4 substrands, 12 concepts
- Prerequisite relationships between concepts
- 8 lessons with Markdown content
- 100+ questions tagged to concepts
- Demo users (admin, teacher, student)

## Import Templates

Templates for bulk import are in `/data/templates/`:
- `questions_template.csv` - CSV format for questions
- `questions_template.json` - JSON format for questions
- `curriculum_template.json` - Full curriculum structure

## Development

See [agent-work.md](./agent-work.md) for detailed development tracking and TODO items.

## License

MIT
