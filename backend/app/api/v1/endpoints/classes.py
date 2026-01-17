from typing import List
import secrets
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.api.deps import get_current_user, require_teacher, require_student
from app.models.user import User, StudentProfile, TeacherProfile
from app.models.classes import Class, ClassMember
from app.models.learning import Mastery
from app.models.curriculum import Concept, Substrand, Strand

router = APIRouter()


# ============ CLASS MANAGEMENT (TEACHER) ============

@router.post("/")
def create_class(
    name: str,
    subject_id: int = None,
    grade_id: int = None,
    description: str = None,
    current_user: User = Depends(require_teacher),
    db: Session = Depends(get_db),
):
    """Create a new class (teacher only)."""
    teacher = db.query(TeacherProfile).filter(
        TeacherProfile.user_id == current_user.id
    ).first()

    if not teacher:
        raise HTTPException(status_code=404, detail="Teacher profile not found")

    # Generate unique class code
    code = secrets.token_hex(3).upper()  # 6-character hex code

    new_class = Class(
        teacher_id=teacher.id,
        name=name,
        code=code,
        subject_id=subject_id,
        grade_id=grade_id,
        description=description,
    )
    db.add(new_class)
    db.commit()
    db.refresh(new_class)

    return {
        "id": new_class.id,
        "name": new_class.name,
        "code": new_class.code,
        "subject_id": new_class.subject_id,
        "grade_id": new_class.grade_id,
        "description": new_class.description,
        "created_at": new_class.created_at,
    }


@router.get("/", response_model=List[dict])
def list_teacher_classes(
    current_user: User = Depends(require_teacher),
    db: Session = Depends(get_db),
):
    """List all classes for the current teacher."""
    teacher = db.query(TeacherProfile).filter(
        TeacherProfile.user_id == current_user.id
    ).first()

    classes = db.query(Class).filter(Class.teacher_id == teacher.id).all()

    return [
        {
            "id": c.id,
            "name": c.name,
            "code": c.code,
            "subject_id": c.subject_id,
            "grade_id": c.grade_id,
            "description": c.description,
            "member_count": len(c.members),
            "created_at": c.created_at,
        }
        for c in classes
    ]


@router.get("/{class_id}")
def get_class(
    class_id: int,
    current_user: User = Depends(require_teacher),
    db: Session = Depends(get_db),
):
    """Get class details including members."""
    teacher = db.query(TeacherProfile).filter(
        TeacherProfile.user_id == current_user.id
    ).first()

    class_ = db.query(Class).filter(
        Class.id == class_id,
        Class.teacher_id == teacher.id,
    ).first()

    if not class_:
        raise HTTPException(status_code=404, detail="Class not found")

    # Get members with basic info
    members = []
    for member in class_.members:
        student = member.student
        user = student.user
        members.append({
            "id": student.id,
            "name": user.full_name,
            "email": user.email,
            "joined_at": member.joined_at,
        })

    return {
        "id": class_.id,
        "name": class_.name,
        "code": class_.code,
        "subject_id": class_.subject_id,
        "grade_id": class_.grade_id,
        "description": class_.description,
        "members": members,
        "created_at": class_.created_at,
    }


@router.delete("/{class_id}")
def delete_class(
    class_id: int,
    current_user: User = Depends(require_teacher),
    db: Session = Depends(get_db),
):
    """Delete a class (teacher only)."""
    teacher = db.query(TeacherProfile).filter(
        TeacherProfile.user_id == current_user.id
    ).first()

    class_ = db.query(Class).filter(
        Class.id == class_id,
        Class.teacher_id == teacher.id,
    ).first()

    if not class_:
        raise HTTPException(status_code=404, detail="Class not found")

    # Remove members first
    db.query(ClassMember).filter(ClassMember.class_id == class_id).delete()

    db.delete(class_)
    db.commit()

    return {"message": "Class deleted"}


# ============ CLASS WEAKNESS HEATMAP ============

@router.get("/{class_id}/weakness-heatmap")
def get_class_weakness_heatmap(
    class_id: int,
    current_user: User = Depends(require_teacher),
    db: Session = Depends(get_db),
):
    """Get aggregated weakness data for a class."""
    teacher = db.query(TeacherProfile).filter(
        TeacherProfile.user_id == current_user.id
    ).first()

    class_ = db.query(Class).filter(
        Class.id == class_id,
        Class.teacher_id == teacher.id,
    ).first()

    if not class_:
        raise HTTPException(status_code=404, detail="Class not found")

    if not class_.subject_id:
        raise HTTPException(status_code=400, detail="Class has no subject assigned")

    # Get all student IDs in class
    student_ids = [m.student_id for m in class_.members]

    if not student_ids:
        return {
            "class_id": class_id,
            "class_name": class_.name,
            "subject_id": class_.subject_id,
            "concepts": [],
            "student_count": 0,
        }

    # Get all concepts for the subject
    concepts = db.query(Concept).join(Substrand).join(Strand).filter(
        Strand.subject_id == class_.subject_id
    ).all()

    # Aggregate mastery per concept
    concept_data = []
    for concept in concepts:
        masteries = db.query(Mastery).filter(
            Mastery.student_id.in_(student_ids),
            Mastery.concept_id == concept.id,
        ).all()

        if masteries:
            avg_mastery = sum(m.mastery_score for m in masteries) / len(masteries)
            students_struggling = sum(1 for m in masteries if m.mastery_score < 0.7)
        else:
            avg_mastery = 0.0
            students_struggling = len(student_ids)

        substrand = db.query(Substrand).filter(Substrand.id == concept.substrand_id).first()
        strand = db.query(Strand).filter(Strand.id == substrand.strand_id).first() if substrand else None

        concept_data.append({
            "concept_id": concept.id,
            "concept_name": concept.name,
            "strand_name": strand.name if strand else "",
            "substrand_name": substrand.name if substrand else "",
            "avg_mastery": round(avg_mastery, 2),
            "students_struggling": students_struggling,
            "students_assessed": len(masteries),
        })

    # Sort by avg_mastery (weakest first)
    concept_data.sort(key=lambda x: x["avg_mastery"])

    return {
        "class_id": class_id,
        "class_name": class_.name,
        "subject_id": class_.subject_id,
        "concepts": concept_data,
        "student_count": len(student_ids),
    }


# ============ STUDENT JOIN CLASS ============

@router.post("/join")
def join_class(
    code: str,
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    """Join a class using class code (student only)."""
    student = db.query(StudentProfile).filter(
        StudentProfile.user_id == current_user.id
    ).first()

    if not student:
        raise HTTPException(status_code=404, detail="Student profile not found")

    # Find class by code
    class_ = db.query(Class).filter(Class.code == code.upper()).first()

    if not class_:
        raise HTTPException(status_code=404, detail="Class not found. Check the code and try again.")

    # Check if already a member
    existing = db.query(ClassMember).filter(
        ClassMember.class_id == class_.id,
        ClassMember.student_id == student.id,
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="Already a member of this class")

    # Add as member
    member = ClassMember(
        class_id=class_.id,
        student_id=student.id,
    )
    db.add(member)
    db.commit()

    return {
        "message": f"Successfully joined {class_.name}",
        "class_id": class_.id,
        "class_name": class_.name,
    }


@router.get("/my-classes", response_model=List[dict])
def list_student_classes(
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    """List all classes the student is a member of."""
    student = db.query(StudentProfile).filter(
        StudentProfile.user_id == current_user.id
    ).first()

    memberships = db.query(ClassMember).filter(
        ClassMember.student_id == student.id
    ).all()

    classes = []
    for membership in memberships:
        class_ = membership.class_
        teacher = class_.teacher
        teacher_user = teacher.user

        classes.append({
            "id": class_.id,
            "name": class_.name,
            "teacher_name": teacher_user.full_name,
            "subject_id": class_.subject_id,
            "joined_at": membership.joined_at,
        })

    return classes


@router.delete("/leave/{class_id}")
def leave_class(
    class_id: int,
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    """Leave a class (student only)."""
    student = db.query(StudentProfile).filter(
        StudentProfile.user_id == current_user.id
    ).first()

    membership = db.query(ClassMember).filter(
        ClassMember.class_id == class_id,
        ClassMember.student_id == student.id,
    ).first()

    if not membership:
        raise HTTPException(status_code=404, detail="Not a member of this class")

    db.delete(membership)
    db.commit()

    return {"message": "Successfully left the class"}
