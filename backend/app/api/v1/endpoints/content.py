from typing import List
import json
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.api.deps import get_current_user, require_admin
from app.models.user import User
from app.models.content import Lesson, Question, QuestionConcept, LessonStatus
from app.models.curriculum import Concept, Subject, Grade
from app.schemas.content import (
    LessonCreate, LessonUpdate, LessonResponse,
    QuestionCreate, QuestionUpdate, QuestionResponse, QuestionBulkImport,
)

router = APIRouter()


# ============ LESSONS ============

@router.get("/lessons", response_model=List[LessonResponse])
def list_lessons(
    concept_id: int = None,
    status: str = None,
    db: Session = Depends(get_db),
):
    """List lessons, optionally filtered by concept or status."""
    query = db.query(Lesson)
    if concept_id:
        query = query.filter(Lesson.concept_id == concept_id)
    if status:
        query = query.filter(Lesson.status == status)
    return query.all()


@router.post("/lessons", response_model=LessonResponse)
def create_lesson(
    data: LessonCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """Create a new lesson (admin only)."""
    # Verify concept exists
    concept = db.query(Concept).filter(Concept.id == data.concept_id).first()
    if not concept:
        raise HTTPException(status_code=404, detail="Concept not found")

    lesson = Lesson(**data.model_dump())
    db.add(lesson)
    db.commit()
    db.refresh(lesson)
    return lesson


@router.get("/lessons/{lesson_id}", response_model=LessonResponse)
def get_lesson(lesson_id: int, db: Session = Depends(get_db)):
    """Get a lesson by ID."""
    lesson = db.query(Lesson).filter(Lesson.id == lesson_id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")
    return lesson


@router.put("/lessons/{lesson_id}", response_model=LessonResponse)
def update_lesson(
    lesson_id: int,
    data: LessonUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """Update a lesson (admin only)."""
    lesson = db.query(Lesson).filter(Lesson.id == lesson_id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(lesson, field, value)

    # Increment version on content change
    if data.markdown_body:
        lesson.version += 1

    db.commit()
    db.refresh(lesson)
    return lesson


@router.delete("/lessons/{lesson_id}")
def delete_lesson(
    lesson_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """Delete a lesson (admin only)."""
    lesson = db.query(Lesson).filter(Lesson.id == lesson_id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")

    db.delete(lesson)
    db.commit()
    return {"message": "Lesson deleted"}


@router.post("/lessons/{lesson_id}/publish", response_model=LessonResponse)
def publish_lesson(
    lesson_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """Publish a lesson (change status from draft to published)."""
    lesson = db.query(Lesson).filter(Lesson.id == lesson_id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")

    lesson.status = LessonStatus.PUBLISHED
    db.commit()
    db.refresh(lesson)
    return lesson


@router.post("/lessons/{lesson_id}/unpublish", response_model=LessonResponse)
def unpublish_lesson(
    lesson_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """Unpublish a lesson (change status back to draft)."""
    lesson = db.query(Lesson).filter(Lesson.id == lesson_id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")

    lesson.status = LessonStatus.DRAFT
    db.commit()
    db.refresh(lesson)
    return lesson


# ============ QUESTIONS ============

@router.get("/questions", response_model=List[QuestionResponse])
def list_questions(
    subject_id: int = None,
    grade_id: int = None,
    concept_id: int = None,
    difficulty: int = None,
    db: Session = Depends(get_db),
):
    """List questions with optional filters."""
    query = db.query(Question)

    if subject_id:
        query = query.filter(Question.subject_id == subject_id)
    if grade_id:
        query = query.filter(Question.grade_id == grade_id)
    if concept_id:
        query = query.join(QuestionConcept).filter(QuestionConcept.concept_id == concept_id)
    if difficulty:
        query = query.filter(Question.difficulty == difficulty)

    questions = query.all()

    # Add concept_ids to response
    result = []
    for q in questions:
        q_dict = {
            "id": q.id,
            "subject_id": q.subject_id,
            "grade_id": q.grade_id,
            "question_type": q.question_type.value,
            "difficulty": q.difficulty,
            "stem": q.stem,
            "options": q.options,
            "correct_answer": q.correct_answer,
            "solution_explanation": q.solution_explanation,
            "language": q.language,
            "created_at": q.created_at,
            "concept_ids": [qc.concept_id for qc in q.question_concepts],
        }
        result.append(q_dict)

    return result


@router.post("/questions", response_model=QuestionResponse)
def create_question(
    data: QuestionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """Create a new question (admin only)."""
    # Verify subject and grade exist
    subject = db.query(Subject).filter(Subject.id == data.subject_id).first()
    grade = db.query(Grade).filter(Grade.id == data.grade_id).first()

    if not subject or not grade:
        raise HTTPException(status_code=404, detail="Subject or grade not found")

    # Validate difficulty
    if data.difficulty < 1 or data.difficulty > 10:
        raise HTTPException(status_code=400, detail="Difficulty must be between 1 and 10")

    # Create question
    question_data = data.model_dump(exclude={"concept_ids"})
    question = Question(**question_data)
    db.add(question)
    db.commit()
    db.refresh(question)

    # Add concept tags
    for concept_id in data.concept_ids[:3]:  # Max 3 concepts
        concept = db.query(Concept).filter(Concept.id == concept_id).first()
        if concept:
            qc = QuestionConcept(
                question_id=question.id,
                concept_id=concept_id,
                is_primary=1 if concept_id == data.concept_ids[0] else 0,
            )
            db.add(qc)

    db.commit()

    return {
        "id": question.id,
        "subject_id": question.subject_id,
        "grade_id": question.grade_id,
        "question_type": question.question_type.value,
        "difficulty": question.difficulty,
        "stem": question.stem,
        "options": question.options,
        "correct_answer": question.correct_answer,
        "solution_explanation": question.solution_explanation,
        "language": question.language,
        "created_at": question.created_at,
        "concept_ids": data.concept_ids[:3],
    }


@router.get("/questions/{question_id}", response_model=QuestionResponse)
def get_question(question_id: int, db: Session = Depends(get_db)):
    """Get a question by ID."""
    question = db.query(Question).filter(Question.id == question_id).first()
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")

    return {
        "id": question.id,
        "subject_id": question.subject_id,
        "grade_id": question.grade_id,
        "question_type": question.question_type.value,
        "difficulty": question.difficulty,
        "stem": question.stem,
        "options": question.options,
        "correct_answer": question.correct_answer,
        "solution_explanation": question.solution_explanation,
        "language": question.language,
        "created_at": question.created_at,
        "concept_ids": [qc.concept_id for qc in question.question_concepts],
    }


@router.put("/questions/{question_id}", response_model=QuestionResponse)
def update_question(
    question_id: int,
    data: QuestionUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """Update a question (admin only)."""
    question = db.query(Question).filter(Question.id == question_id).first()
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")

    # Update question fields
    update_data = data.model_dump(exclude={"concept_ids"}, exclude_unset=True)
    for field, value in update_data.items():
        setattr(question, field, value)

    # Update concept tags if provided
    if data.concept_ids is not None:
        # Remove existing tags
        db.query(QuestionConcept).filter(QuestionConcept.question_id == question_id).delete()

        # Add new tags
        for i, concept_id in enumerate(data.concept_ids[:3]):
            qc = QuestionConcept(
                question_id=question_id,
                concept_id=concept_id,
                is_primary=1 if i == 0 else 0,
            )
            db.add(qc)

    db.commit()
    db.refresh(question)

    return {
        "id": question.id,
        "subject_id": question.subject_id,
        "grade_id": question.grade_id,
        "question_type": question.question_type.value,
        "difficulty": question.difficulty,
        "stem": question.stem,
        "options": question.options,
        "correct_answer": question.correct_answer,
        "solution_explanation": question.solution_explanation,
        "language": question.language,
        "created_at": question.created_at,
        "concept_ids": [qc.concept_id for qc in question.question_concepts],
    }


@router.delete("/questions/{question_id}")
def delete_question(
    question_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """Delete a question (admin only)."""
    question = db.query(Question).filter(Question.id == question_id).first()
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")

    # Delete concept tags first
    db.query(QuestionConcept).filter(QuestionConcept.question_id == question_id).delete()

    db.delete(question)
    db.commit()
    return {"message": "Question deleted"}


@router.post("/questions/bulk-import")
def bulk_import_questions(
    data: QuestionBulkImport,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """Bulk import questions from JSON (admin only)."""
    created = 0
    errors = []

    for i, q_data in enumerate(data.questions):
        try:
            # Validate subject and grade
            subject = db.query(Subject).filter(Subject.id == q_data.subject_id).first()
            grade = db.query(Grade).filter(Grade.id == q_data.grade_id).first()

            if not subject or not grade:
                errors.append({"index": i, "error": "Subject or grade not found"})
                continue

            # Create question
            question_data = q_data.model_dump(exclude={"concept_ids"})
            question = Question(**question_data)
            db.add(question)
            db.flush()

            # Add concept tags
            for concept_id in q_data.concept_ids[:3]:
                qc = QuestionConcept(
                    question_id=question.id,
                    concept_id=concept_id,
                    is_primary=1 if concept_id == q_data.concept_ids[0] else 0,
                )
                db.add(qc)

            created += 1

        except Exception as e:
            errors.append({"index": i, "error": str(e)})

    db.commit()

    return {
        "created": created,
        "errors": errors,
        "total": len(data.questions),
    }


@router.post("/questions/bulk-import-csv")
async def bulk_import_questions_csv(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """Bulk import questions from CSV file (admin only)."""
    import csv
    import io

    content = await file.read()
    decoded = content.decode("utf-8")
    reader = csv.DictReader(io.StringIO(decoded))

    created = 0
    errors = []

    for i, row in enumerate(reader):
        try:
            # Parse CSV row
            subject_id = int(row["subject_id"])
            grade_id = int(row["grade_id"])
            question_type = row.get("question_type", "multiple_choice")
            difficulty = int(row.get("difficulty", 5))
            stem = row["stem"]
            options = json.loads(row.get("options", "[]"))
            correct_answer = row["correct_answer"]
            solution_explanation = row.get("solution_explanation", "")
            concept_ids = [int(x.strip()) for x in row.get("concept_ids", "").split(",") if x.strip()]

            # Create question
            question = Question(
                subject_id=subject_id,
                grade_id=grade_id,
                question_type=question_type,
                difficulty=difficulty,
                stem=stem,
                options=options,
                correct_answer=correct_answer,
                solution_explanation=solution_explanation,
            )
            db.add(question)
            db.flush()

            # Add concept tags
            for j, concept_id in enumerate(concept_ids[:3]):
                qc = QuestionConcept(
                    question_id=question.id,
                    concept_id=concept_id,
                    is_primary=1 if j == 0 else 0,
                )
                db.add(qc)

            created += 1

        except Exception as e:
            errors.append({"row": i + 2, "error": str(e)})

    db.commit()

    return {
        "created": created,
        "errors": errors,
    }
