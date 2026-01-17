from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.api.deps import get_current_user, require_student
from app.models.user import User, StudentProfile
from app.models.content import Question, Lesson, LessonStatus
from app.models.learning import Assessment, AssessmentItem, Attempt, Mastery
from app.models.curriculum import Concept
from app.schemas.learning import (
    AssessmentCreate, AssessmentResponse,
    AttemptCreate, AttemptResponse,
    MasteryResponse, LearningPathResponse, WeaknessMapResponse,
)
from app.services.learning_engine import LearningEngine

router = APIRouter()


# ============ DIAGNOSTIC ============

@router.post("/diagnostic/start", response_model=AssessmentResponse)
def start_diagnostic(
    subject_id: int,
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    """Start a diagnostic assessment for a subject."""
    # Get student profile
    student = db.query(StudentProfile).filter(
        StudentProfile.user_id == current_user.id
    ).first()

    if not student:
        raise HTTPException(status_code=404, detail="Student profile not found")

    if not student.grade_id:
        raise HTTPException(status_code=400, detail="Please complete onboarding first")

    # Check for existing in-progress diagnostic
    existing = db.query(Assessment).filter(
        Assessment.student_id == student.id,
        Assessment.subject_id == subject_id,
        Assessment.assessment_type == "diagnostic",
        Assessment.status == "in_progress",
    ).first()

    if existing:
        return existing

    # Create new diagnostic
    engine = LearningEngine(db)
    assessment = engine.create_diagnostic_assessment(student, subject_id)

    return assessment


@router.get("/diagnostic/{assessment_id}/next-question")
def get_next_question(
    assessment_id: int,
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    """Get the next question in a diagnostic assessment."""
    student = db.query(StudentProfile).filter(
        StudentProfile.user_id == current_user.id
    ).first()

    assessment = db.query(Assessment).filter(
        Assessment.id == assessment_id,
        Assessment.student_id == student.id,
    ).first()

    if not assessment:
        raise HTTPException(status_code=404, detail="Assessment not found")

    if assessment.status == "completed":
        raise HTTPException(status_code=400, detail="Assessment already completed")

    # Get recent performance
    recent_attempts = db.query(Attempt).filter(
        Attempt.assessment_id == assessment_id
    ).order_by(Attempt.created_at.desc()).limit(3).all()

    recent_correct = sum(1 for a in recent_attempts if a.is_correct)
    recent_wrong = sum(1 for a in recent_attempts if not a.is_correct)

    engine = LearningEngine(db)
    question = engine.get_next_diagnostic_question(assessment, recent_correct, recent_wrong)

    if not question:
        # No more questions - complete assessment
        assessment.status = "completed"
        assessment.completed_at = datetime.utcnow()

        # Calculate score
        total_attempts = db.query(Attempt).filter(
            Attempt.assessment_id == assessment_id
        ).count()
        correct_attempts = db.query(Attempt).filter(
            Attempt.assessment_id == assessment_id,
            Attempt.is_correct == True,
        ).count()

        assessment.correct_count = correct_attempts
        assessment.score = (correct_attempts / total_attempts * 100) if total_attempts > 0 else 0

        db.commit()

        return {
            "completed": True,
            "score": assessment.score,
            "correct": correct_attempts,
            "total": total_attempts,
        }

    return {
        "completed": False,
        "question": {
            "id": question.id,
            "stem": question.stem,
            "options": question.options,
            "question_type": question.question_type.value,
            "difficulty": question.difficulty,
        },
        "progress": {
            "answered": db.query(Attempt).filter(
                Attempt.assessment_id == assessment_id
            ).count(),
            "total": assessment.total_questions,
        },
    }


# ============ SUBMIT ANSWER ============

@router.post("/submit-answer", response_model=AttemptResponse)
def submit_answer(
    data: AttemptCreate,
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    """Submit an answer to a question."""
    student = db.query(StudentProfile).filter(
        StudentProfile.user_id == current_user.id
    ).first()

    question = db.query(Question).filter(Question.id == data.question_id).first()
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")

    # Determine if correct
    is_correct = False
    if not data.is_skip and data.response:
        is_correct = data.response.strip().lower() == question.correct_answer.strip().lower()

    # Record attempt
    attempt = Attempt(
        student_id=student.id,
        question_id=data.question_id,
        assessment_id=data.assessment_id,
        response=data.response,
        is_correct=is_correct,
        is_skip=data.is_skip,
        time_taken_seconds=data.time_taken_seconds,
        hint_used=data.hint_used,
    )
    db.add(attempt)
    db.commit()

    # Update mastery scores
    engine = LearningEngine(db)
    engine.update_mastery(student.id, question, is_correct, data.is_skip)

    return {
        "id": attempt.id,
        "question_id": attempt.question_id,
        "response": attempt.response,
        "is_correct": is_correct,
        "is_skip": data.is_skip,
        "correct_answer": question.correct_answer,
        "solution_explanation": question.solution_explanation,
        "created_at": attempt.created_at,
    }


# ============ WEAKNESS MAP ============

@router.get("/weakness-map/{subject_id}")
def get_weakness_map(
    subject_id: int,
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    """Get weakness map for a subject."""
    student = db.query(StudentProfile).filter(
        StudentProfile.user_id == current_user.id
    ).first()

    engine = LearningEngine(db)
    return engine.generate_weakness_map(student.id, subject_id)


# ============ LEARNING PATH ============

@router.get("/learning-path/{subject_id}")
def get_learning_path(
    subject_id: int,
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    """Get personalized learning path for a subject."""
    student = db.query(StudentProfile).filter(
        StudentProfile.user_id == current_user.id
    ).first()

    engine = LearningEngine(db)
    return engine.generate_learning_path(student.id, subject_id)


# ============ LESSON ============

@router.get("/lesson/{concept_id}")
def get_lesson(
    concept_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get the lesson for a concept."""
    lesson = db.query(Lesson).filter(
        Lesson.concept_id == concept_id,
        Lesson.status == LessonStatus.PUBLISHED,
    ).first()

    if not lesson:
        raise HTTPException(status_code=404, detail="No published lesson found for this concept")

    concept = db.query(Concept).filter(Concept.id == concept_id).first()

    return {
        "id": lesson.id,
        "concept_id": concept_id,
        "concept_name": concept.name if concept else "",
        "title": lesson.title,
        "markdown_body": lesson.markdown_body,
        "language": lesson.language,
    }


# ============ PRACTICE ============

@router.post("/practice/start")
def start_practice(
    concept_id: int,
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    """Start a practice set for a concept."""
    student = db.query(StudentProfile).filter(
        StudentProfile.user_id == current_user.id
    ).first()

    engine = LearningEngine(db)
    assessment = engine.create_practice_set(student.id, concept_id)

    # Get first question
    first_item = db.query(AssessmentItem).filter(
        AssessmentItem.assessment_id == assessment.id,
        AssessmentItem.order == 1,
    ).first()

    question = db.query(Question).filter(Question.id == first_item.question_id).first()

    return {
        "assessment_id": assessment.id,
        "total_questions": assessment.total_questions,
        "first_question": {
            "id": question.id,
            "stem": question.stem,
            "options": question.options,
            "question_type": question.question_type.value,
        },
    }


@router.get("/practice/{assessment_id}/next-question")
def get_next_practice_question(
    assessment_id: int,
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    """Get next question in practice set."""
    student = db.query(StudentProfile).filter(
        StudentProfile.user_id == current_user.id
    ).first()

    assessment = db.query(Assessment).filter(
        Assessment.id == assessment_id,
        Assessment.student_id == student.id,
    ).first()

    if not assessment:
        raise HTTPException(status_code=404, detail="Assessment not found")

    # Get answered question IDs
    answered_ids = [a[0] for a in db.query(Attempt.question_id).filter(
        Attempt.assessment_id == assessment_id
    ).all()]

    # Get next unanswered question
    next_item = db.query(AssessmentItem).filter(
        AssessmentItem.assessment_id == assessment_id,
        ~AssessmentItem.question_id.in_(answered_ids) if answered_ids else True,
    ).order_by(AssessmentItem.order).first()

    if not next_item:
        # Complete assessment
        assessment.status = "completed"
        assessment.completed_at = datetime.utcnow()

        correct_count = db.query(Attempt).filter(
            Attempt.assessment_id == assessment_id,
            Attempt.is_correct == True,
        ).count()

        assessment.correct_count = correct_count
        assessment.score = (correct_count / assessment.total_questions * 100) if assessment.total_questions > 0 else 0

        db.commit()

        return {
            "completed": True,
            "score": assessment.score,
            "correct": correct_count,
            "total": assessment.total_questions,
        }

    question = db.query(Question).filter(Question.id == next_item.question_id).first()

    return {
        "completed": False,
        "question": {
            "id": question.id,
            "stem": question.stem,
            "options": question.options,
            "question_type": question.question_type.value,
        },
        "progress": {
            "answered": len(answered_ids),
            "total": assessment.total_questions,
        },
    }


# ============ RETEST ============

@router.post("/retest/start")
def start_retest(
    concept_id: int,
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    """Start a retest for a concept."""
    student = db.query(StudentProfile).filter(
        StudentProfile.user_id == current_user.id
    ).first()

    engine = LearningEngine(db)
    assessment = engine.create_retest(student.id, concept_id)

    first_item = db.query(AssessmentItem).filter(
        AssessmentItem.assessment_id == assessment.id,
        AssessmentItem.order == 1,
    ).first()

    question = db.query(Question).filter(Question.id == first_item.question_id).first()

    return {
        "assessment_id": assessment.id,
        "total_questions": assessment.total_questions,
        "first_question": {
            "id": question.id,
            "stem": question.stem,
            "options": question.options,
            "question_type": question.question_type.value,
        },
    }


# ============ NEXT ACTIVITY ============

@router.get("/next-activity/{subject_id}")
def get_next_activity(
    subject_id: int,
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    """Get recommended next activity."""
    student = db.query(StudentProfile).filter(
        StudentProfile.user_id == current_user.id
    ).first()

    engine = LearningEngine(db)
    return engine.get_next_activity(student.id, subject_id)


# ============ MASTERY ============

@router.get("/mastery", response_model=List[MasteryResponse])
def get_all_mastery(
    subject_id: Optional[int] = None,
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    """Get mastery scores for all concepts."""
    student = db.query(StudentProfile).filter(
        StudentProfile.user_id == current_user.id
    ).first()

    query = db.query(Mastery).filter(Mastery.student_id == student.id)

    if subject_id:
        # Filter by subject through concept chain
        from app.models.curriculum import Concept, Substrand, Strand

        concept_ids = db.query(Concept.id).join(Substrand).join(Strand).filter(
            Strand.subject_id == subject_id
        ).all()
        concept_ids = [c[0] for c in concept_ids]
        query = query.filter(Mastery.concept_id.in_(concept_ids))

    masteries = query.all()

    result = []
    for m in masteries:
        concept = db.query(Concept).filter(Concept.id == m.concept_id).first()
        result.append({
            "id": m.id,
            "concept_id": m.concept_id,
            "concept_name": concept.name if concept else "",
            "mastery_score": m.mastery_score,
            "confidence": m.confidence,
            "attempts_count": m.attempts_count,
            "last_seen": m.last_seen,
        })

    return result


@router.get("/mastery/{concept_id}", response_model=MasteryResponse)
def get_concept_mastery(
    concept_id: int,
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    """Get mastery score for a specific concept."""
    student = db.query(StudentProfile).filter(
        StudentProfile.user_id == current_user.id
    ).first()

    mastery = db.query(Mastery).filter(
        Mastery.student_id == student.id,
        Mastery.concept_id == concept_id,
    ).first()

    concept = db.query(Concept).filter(Concept.id == concept_id).first()

    if not mastery:
        return {
            "id": 0,
            "concept_id": concept_id,
            "concept_name": concept.name if concept else "",
            "mastery_score": 0.0,
            "confidence": 0.0,
            "attempts_count": 0,
            "last_seen": None,
        }

    return {
        "id": mastery.id,
        "concept_id": concept_id,
        "concept_name": concept.name if concept else "",
        "mastery_score": mastery.mastery_score,
        "confidence": mastery.confidence,
        "attempts_count": mastery.attempts_count,
        "last_seen": mastery.last_seen,
    }
