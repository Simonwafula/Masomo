from typing import List, Optional
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.core.database import get_db
from app.api.deps import get_current_user, require_student, require_teacher
from app.models.user import User, StudentProfile, TeacherProfile
from app.models.learning import Attempt, Mastery, Assessment
from app.models.curriculum import Concept, Substrand, Strand, Subject

router = APIRouter()


# ============ STUDENT ANALYTICS ============

@router.get("/student/progress/{subject_id}")
def get_student_progress(
    subject_id: int,
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    """Get detailed progress for a student in a subject."""
    student = db.query(StudentProfile).filter(
        StudentProfile.user_id == current_user.id
    ).first()

    # Get all concepts for subject
    concepts = db.query(Concept).join(Substrand).join(Strand).filter(
        Strand.subject_id == subject_id
    ).all()

    # Get mastery for each concept
    mastered = 0
    in_progress = 0
    not_started = 0

    concept_progress = []
    for concept in concepts:
        mastery = db.query(Mastery).filter(
            Mastery.student_id == student.id,
            Mastery.concept_id == concept.id,
        ).first()

        if mastery:
            if mastery.mastery_score >= 0.7:
                mastered += 1
                status = "mastered"
            else:
                in_progress += 1
                status = "in_progress"
        else:
            not_started += 1
            status = "not_started"

        substrand = db.query(Substrand).filter(Substrand.id == concept.substrand_id).first()

        concept_progress.append({
            "concept_id": concept.id,
            "concept_name": concept.name,
            "substrand_name": substrand.name if substrand else "",
            "mastery_score": mastery.mastery_score if mastery else 0.0,
            "status": status,
        })

    # Get recent activity
    recent_attempts = db.query(Attempt).filter(
        Attempt.student_id == student.id
    ).order_by(Attempt.created_at.desc()).limit(10).all()

    return {
        "subject_id": subject_id,
        "total_concepts": len(concepts),
        "mastered": mastered,
        "in_progress": in_progress,
        "not_started": not_started,
        "completion_percentage": round((mastered / len(concepts) * 100) if concepts else 0, 1),
        "concepts": concept_progress,
        "recent_activity_count": len(recent_attempts),
    }


@router.get("/student/history")
def get_student_history(
    subject_id: Optional[int] = None,
    limit: int = 50,
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    """Get attempt history for a student."""
    student = db.query(StudentProfile).filter(
        StudentProfile.user_id == current_user.id
    ).first()

    query = db.query(Attempt).filter(Attempt.student_id == student.id)

    if subject_id:
        # Filter by subject through question
        from app.models.content import Question
        query = query.join(Question).filter(Question.subject_id == subject_id)

    attempts = query.order_by(Attempt.created_at.desc()).limit(limit).all()

    result = []
    for attempt in attempts:
        from app.models.content import Question
        question = db.query(Question).filter(Question.id == attempt.question_id).first()

        result.append({
            "id": attempt.id,
            "question_stem": question.stem[:100] + "..." if len(question.stem) > 100 else question.stem,
            "response": attempt.response,
            "is_correct": attempt.is_correct,
            "is_skip": attempt.is_skip,
            "time_taken_seconds": attempt.time_taken_seconds,
            "created_at": attempt.created_at,
        })

    return result


@router.get("/student/daily-streak")
def get_daily_streak(
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    """Get student's daily learning streak."""
    student = db.query(StudentProfile).filter(
        StudentProfile.user_id == current_user.id
    ).first()

    # Get dates with activity in last 30 days
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)

    activity_dates = db.query(
        func.date(Attempt.created_at)
    ).filter(
        Attempt.student_id == student.id,
        Attempt.created_at >= thirty_days_ago,
    ).distinct().order_by(func.date(Attempt.created_at).desc()).all()

    activity_dates = [d[0] for d in activity_dates]

    # Calculate streak
    streak = 0
    today = datetime.utcnow().date()

    for i, date in enumerate(activity_dates):
        expected_date = today - timedelta(days=i)
        if date == expected_date:
            streak += 1
        else:
            break

    return {
        "current_streak": streak,
        "active_days_last_30": len(activity_dates),
        "activity_dates": [str(d) for d in activity_dates],
    }


# ============ CLASS ANALYTICS (TEACHER) ============

@router.get("/class/{class_id}/summary")
def get_class_summary(
    class_id: int,
    current_user: User = Depends(require_teacher),
    db: Session = Depends(get_db),
):
    """Get summary analytics for a class."""
    teacher = db.query(TeacherProfile).filter(
        TeacherProfile.user_id == current_user.id
    ).first()

    from app.models.classes import Class, ClassMember

    class_ = db.query(Class).filter(
        Class.id == class_id,
        Class.teacher_id == teacher.id,
    ).first()

    if not class_:
        raise HTTPException(status_code=404, detail="Class not found")

    student_ids = [m.student_id for m in class_.members]

    if not student_ids:
        return {
            "class_id": class_id,
            "class_name": class_.name,
            "student_count": 0,
            "avg_mastery": 0,
            "active_students_week": 0,
            "total_attempts_week": 0,
        }

    # Calculate average mastery across all students and concepts
    avg_mastery = db.query(func.avg(Mastery.mastery_score)).filter(
        Mastery.student_id.in_(student_ids)
    ).scalar() or 0

    # Get activity in last week
    week_ago = datetime.utcnow() - timedelta(days=7)

    active_students = db.query(func.count(func.distinct(Attempt.student_id))).filter(
        Attempt.student_id.in_(student_ids),
        Attempt.created_at >= week_ago,
    ).scalar() or 0

    total_attempts = db.query(func.count(Attempt.id)).filter(
        Attempt.student_id.in_(student_ids),
        Attempt.created_at >= week_ago,
    ).scalar() or 0

    return {
        "class_id": class_id,
        "class_name": class_.name,
        "student_count": len(student_ids),
        "avg_mastery": round(float(avg_mastery), 2),
        "active_students_week": active_students,
        "total_attempts_week": total_attempts,
    }


@router.get("/class/{class_id}/student-rankings")
def get_student_rankings(
    class_id: int,
    current_user: User = Depends(require_teacher),
    db: Session = Depends(get_db),
):
    """Get student rankings by average mastery."""
    teacher = db.query(TeacherProfile).filter(
        TeacherProfile.user_id == current_user.id
    ).first()

    from app.models.classes import Class, ClassMember

    class_ = db.query(Class).filter(
        Class.id == class_id,
        Class.teacher_id == teacher.id,
    ).first()

    if not class_:
        raise HTTPException(status_code=404, detail="Class not found")

    rankings = []
    for member in class_.members:
        student = member.student
        user = student.user

        # Get average mastery
        avg_mastery = db.query(func.avg(Mastery.mastery_score)).filter(
            Mastery.student_id == student.id
        ).scalar() or 0

        # Get attempts count this week
        week_ago = datetime.utcnow() - timedelta(days=7)
        attempts_week = db.query(func.count(Attempt.id)).filter(
            Attempt.student_id == student.id,
            Attempt.created_at >= week_ago,
        ).scalar() or 0

        rankings.append({
            "student_id": student.id,
            "name": user.full_name,
            "avg_mastery": round(float(avg_mastery), 2),
            "attempts_this_week": attempts_week,
        })

    # Sort by mastery (highest first)
    rankings.sort(key=lambda x: x["avg_mastery"], reverse=True)

    # Add rank
    for i, r in enumerate(rankings):
        r["rank"] = i + 1

    return rankings


@router.get("/class/{class_id}/export")
def export_class_report(
    class_id: int,
    current_user: User = Depends(require_teacher),
    db: Session = Depends(get_db),
):
    """Export class report data (for CSV generation on frontend)."""
    teacher = db.query(TeacherProfile).filter(
        TeacherProfile.user_id == current_user.id
    ).first()

    from app.models.classes import Class

    class_ = db.query(Class).filter(
        Class.id == class_id,
        Class.teacher_id == teacher.id,
    ).first()

    if not class_:
        raise HTTPException(status_code=404, detail="Class not found")

    # Get concepts for subject
    if not class_.subject_id:
        concepts = []
    else:
        concepts = db.query(Concept).join(Substrand).join(Strand).filter(
            Strand.subject_id == class_.subject_id
        ).all()

    # Build report data
    report_rows = []
    for member in class_.members:
        student = member.student
        user = student.user

        row = {
            "student_name": user.full_name,
            "email": user.email,
        }

        # Add mastery for each concept
        for concept in concepts:
            mastery = db.query(Mastery).filter(
                Mastery.student_id == student.id,
                Mastery.concept_id == concept.id,
            ).first()

            row[f"concept_{concept.id}"] = round(mastery.mastery_score * 100, 1) if mastery else 0

        report_rows.append(row)

    # Build headers
    headers = ["student_name", "email"] + [f"{c.name}" for c in concepts]

    return {
        "class_name": class_.name,
        "headers": headers,
        "rows": report_rows,
        "concept_names": {f"concept_{c.id}": c.name for c in concepts},
    }
