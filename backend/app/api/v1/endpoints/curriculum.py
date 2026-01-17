from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.api.deps import get_current_user, require_admin
from app.models.user import User
from app.models.curriculum import (
    Curriculum, Subject, Grade, Strand, Substrand, Concept, ConceptPrerequisite
)
from app.schemas.curriculum import (
    CurriculumCreate, CurriculumUpdate, CurriculumResponse,
    SubjectCreate, SubjectUpdate, SubjectResponse,
    GradeCreate, GradeUpdate, GradeResponse,
    StrandCreate, StrandUpdate, StrandResponse,
    SubstrandCreate, SubstrandUpdate, SubstrandResponse,
    ConceptCreate, ConceptUpdate, ConceptResponse,
    ConceptPrerequisiteCreate, ConceptWithPrerequisites,
)

router = APIRouter()


# ============ CURRICULA ============

@router.get("/curricula", response_model=List[CurriculumResponse])
def list_curricula(db: Session = Depends(get_db)):
    """List all curricula."""
    return db.query(Curriculum).all()


@router.post("/curricula", response_model=CurriculumResponse)
def create_curriculum(
    data: CurriculumCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """Create a new curriculum (admin only)."""
    curriculum = Curriculum(**data.model_dump())
    db.add(curriculum)
    db.commit()
    db.refresh(curriculum)
    return curriculum


@router.get("/curricula/{curriculum_id}", response_model=CurriculumResponse)
def get_curriculum(curriculum_id: int, db: Session = Depends(get_db)):
    """Get a curriculum by ID."""
    curriculum = db.query(Curriculum).filter(Curriculum.id == curriculum_id).first()
    if not curriculum:
        raise HTTPException(status_code=404, detail="Curriculum not found")
    return curriculum


@router.put("/curricula/{curriculum_id}", response_model=CurriculumResponse)
def update_curriculum(
    curriculum_id: int,
    data: CurriculumUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """Update a curriculum (admin only)."""
    curriculum = db.query(Curriculum).filter(Curriculum.id == curriculum_id).first()
    if not curriculum:
        raise HTTPException(status_code=404, detail="Curriculum not found")

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(curriculum, field, value)

    db.commit()
    db.refresh(curriculum)
    return curriculum


@router.delete("/curricula/{curriculum_id}")
def delete_curriculum(
    curriculum_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """Delete a curriculum (admin only)."""
    curriculum = db.query(Curriculum).filter(Curriculum.id == curriculum_id).first()
    if not curriculum:
        raise HTTPException(status_code=404, detail="Curriculum not found")

    db.delete(curriculum)
    db.commit()
    return {"message": "Curriculum deleted"}


# ============ SUBJECTS ============

@router.get("/subjects", response_model=List[SubjectResponse])
def list_subjects(curriculum_id: int = None, db: Session = Depends(get_db)):
    """List subjects, optionally filtered by curriculum."""
    query = db.query(Subject)
    if curriculum_id:
        query = query.filter(Subject.curriculum_id == curriculum_id)
    return query.all()


@router.post("/subjects", response_model=SubjectResponse)
def create_subject(
    data: SubjectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """Create a new subject (admin only)."""
    subject = Subject(**data.model_dump())
    db.add(subject)
    db.commit()
    db.refresh(subject)
    return subject


@router.get("/subjects/{subject_id}", response_model=SubjectResponse)
def get_subject(subject_id: int, db: Session = Depends(get_db)):
    """Get a subject by ID."""
    subject = db.query(Subject).filter(Subject.id == subject_id).first()
    if not subject:
        raise HTTPException(status_code=404, detail="Subject not found")
    return subject


@router.put("/subjects/{subject_id}", response_model=SubjectResponse)
def update_subject(
    subject_id: int,
    data: SubjectUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """Update a subject (admin only)."""
    subject = db.query(Subject).filter(Subject.id == subject_id).first()
    if not subject:
        raise HTTPException(status_code=404, detail="Subject not found")

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(subject, field, value)

    db.commit()
    db.refresh(subject)
    return subject


@router.delete("/subjects/{subject_id}")
def delete_subject(
    subject_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """Delete a subject (admin only)."""
    subject = db.query(Subject).filter(Subject.id == subject_id).first()
    if not subject:
        raise HTTPException(status_code=404, detail="Subject not found")

    db.delete(subject)
    db.commit()
    return {"message": "Subject deleted"}


# ============ GRADES ============

@router.get("/grades", response_model=List[GradeResponse])
def list_grades(curriculum_id: int = None, db: Session = Depends(get_db)):
    """List grades, optionally filtered by curriculum."""
    query = db.query(Grade)
    if curriculum_id:
        query = query.filter(Grade.curriculum_id == curriculum_id)
    return query.order_by(Grade.level).all()


@router.post("/grades", response_model=GradeResponse)
def create_grade(
    data: GradeCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """Create a new grade (admin only)."""
    grade = Grade(**data.model_dump())
    db.add(grade)
    db.commit()
    db.refresh(grade)
    return grade


@router.get("/grades/{grade_id}", response_model=GradeResponse)
def get_grade(grade_id: int, db: Session = Depends(get_db)):
    """Get a grade by ID."""
    grade = db.query(Grade).filter(Grade.id == grade_id).first()
    if not grade:
        raise HTTPException(status_code=404, detail="Grade not found")
    return grade


@router.put("/grades/{grade_id}", response_model=GradeResponse)
def update_grade(
    grade_id: int,
    data: GradeUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """Update a grade (admin only)."""
    grade = db.query(Grade).filter(Grade.id == grade_id).first()
    if not grade:
        raise HTTPException(status_code=404, detail="Grade not found")

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(grade, field, value)

    db.commit()
    db.refresh(grade)
    return grade


@router.delete("/grades/{grade_id}")
def delete_grade(
    grade_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """Delete a grade (admin only)."""
    grade = db.query(Grade).filter(Grade.id == grade_id).first()
    if not grade:
        raise HTTPException(status_code=404, detail="Grade not found")

    db.delete(grade)
    db.commit()
    return {"message": "Grade deleted"}


# ============ STRANDS ============

@router.get("/strands", response_model=List[StrandResponse])
def list_strands(
    subject_id: int = None,
    grade_id: int = None,
    db: Session = Depends(get_db),
):
    """List strands, optionally filtered by subject and/or grade."""
    query = db.query(Strand)
    if subject_id:
        query = query.filter(Strand.subject_id == subject_id)
    if grade_id:
        query = query.filter(Strand.grade_id == grade_id)
    return query.order_by(Strand.order).all()


@router.post("/strands", response_model=StrandResponse)
def create_strand(
    data: StrandCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """Create a new strand (admin only)."""
    strand = Strand(**data.model_dump())
    db.add(strand)
    db.commit()
    db.refresh(strand)
    return strand


@router.get("/strands/{strand_id}", response_model=StrandResponse)
def get_strand(strand_id: int, db: Session = Depends(get_db)):
    """Get a strand by ID."""
    strand = db.query(Strand).filter(Strand.id == strand_id).first()
    if not strand:
        raise HTTPException(status_code=404, detail="Strand not found")
    return strand


@router.put("/strands/{strand_id}", response_model=StrandResponse)
def update_strand(
    strand_id: int,
    data: StrandUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """Update a strand (admin only)."""
    strand = db.query(Strand).filter(Strand.id == strand_id).first()
    if not strand:
        raise HTTPException(status_code=404, detail="Strand not found")

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(strand, field, value)

    db.commit()
    db.refresh(strand)
    return strand


@router.delete("/strands/{strand_id}")
def delete_strand(
    strand_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """Delete a strand (admin only)."""
    strand = db.query(Strand).filter(Strand.id == strand_id).first()
    if not strand:
        raise HTTPException(status_code=404, detail="Strand not found")

    db.delete(strand)
    db.commit()
    return {"message": "Strand deleted"}


# ============ SUBSTRANDS ============

@router.get("/substrands", response_model=List[SubstrandResponse])
def list_substrands(strand_id: int = None, db: Session = Depends(get_db)):
    """List substrands, optionally filtered by strand."""
    query = db.query(Substrand)
    if strand_id:
        query = query.filter(Substrand.strand_id == strand_id)
    return query.order_by(Substrand.order).all()


@router.post("/substrands", response_model=SubstrandResponse)
def create_substrand(
    data: SubstrandCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """Create a new substrand (admin only)."""
    substrand = Substrand(**data.model_dump())
    db.add(substrand)
    db.commit()
    db.refresh(substrand)
    return substrand


@router.get("/substrands/{substrand_id}", response_model=SubstrandResponse)
def get_substrand(substrand_id: int, db: Session = Depends(get_db)):
    """Get a substrand by ID."""
    substrand = db.query(Substrand).filter(Substrand.id == substrand_id).first()
    if not substrand:
        raise HTTPException(status_code=404, detail="Substrand not found")
    return substrand


@router.put("/substrands/{substrand_id}", response_model=SubstrandResponse)
def update_substrand(
    substrand_id: int,
    data: SubstrandUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """Update a substrand (admin only)."""
    substrand = db.query(Substrand).filter(Substrand.id == substrand_id).first()
    if not substrand:
        raise HTTPException(status_code=404, detail="Substrand not found")

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(substrand, field, value)

    db.commit()
    db.refresh(substrand)
    return substrand


@router.delete("/substrands/{substrand_id}")
def delete_substrand(
    substrand_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """Delete a substrand (admin only)."""
    substrand = db.query(Substrand).filter(Substrand.id == substrand_id).first()
    if not substrand:
        raise HTTPException(status_code=404, detail="Substrand not found")

    db.delete(substrand)
    db.commit()
    return {"message": "Substrand deleted"}


# ============ CONCEPTS ============

@router.get("/concepts", response_model=List[ConceptResponse])
def list_concepts(substrand_id: int = None, db: Session = Depends(get_db)):
    """List concepts, optionally filtered by substrand."""
    query = db.query(Concept)
    if substrand_id:
        query = query.filter(Concept.substrand_id == substrand_id)
    return query.order_by(Concept.order).all()


@router.post("/concepts", response_model=ConceptResponse)
def create_concept(
    data: ConceptCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """Create a new concept (admin only)."""
    concept = Concept(**data.model_dump())
    db.add(concept)
    db.commit()
    db.refresh(concept)
    return concept


@router.get("/concepts/{concept_id}", response_model=ConceptResponse)
def get_concept(concept_id: int, db: Session = Depends(get_db)):
    """Get a concept by ID."""
    concept = db.query(Concept).filter(Concept.id == concept_id).first()
    if not concept:
        raise HTTPException(status_code=404, detail="Concept not found")
    return concept


@router.put("/concepts/{concept_id}", response_model=ConceptResponse)
def update_concept(
    concept_id: int,
    data: ConceptUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """Update a concept (admin only)."""
    concept = db.query(Concept).filter(Concept.id == concept_id).first()
    if not concept:
        raise HTTPException(status_code=404, detail="Concept not found")

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(concept, field, value)

    db.commit()
    db.refresh(concept)
    return concept


@router.delete("/concepts/{concept_id}")
def delete_concept(
    concept_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """Delete a concept (admin only)."""
    concept = db.query(Concept).filter(Concept.id == concept_id).first()
    if not concept:
        raise HTTPException(status_code=404, detail="Concept not found")

    db.delete(concept)
    db.commit()
    return {"message": "Concept deleted"}


# ============ CONCEPT PREREQUISITES ============

@router.post("/concepts/{concept_id}/prerequisites")
def add_prerequisite(
    concept_id: int,
    prereq_concept_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """Add a prerequisite to a concept (admin only)."""
    # Verify both concepts exist
    concept = db.query(Concept).filter(Concept.id == concept_id).first()
    prereq = db.query(Concept).filter(Concept.id == prereq_concept_id).first()

    if not concept or not prereq:
        raise HTTPException(status_code=404, detail="Concept not found")

    if concept_id == prereq_concept_id:
        raise HTTPException(status_code=400, detail="A concept cannot be its own prerequisite")

    # Check if already exists
    existing = db.query(ConceptPrerequisite).filter(
        ConceptPrerequisite.concept_id == concept_id,
        ConceptPrerequisite.prereq_concept_id == prereq_concept_id,
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="Prerequisite already exists")

    prereq_link = ConceptPrerequisite(
        concept_id=concept_id,
        prereq_concept_id=prereq_concept_id,
    )
    db.add(prereq_link)
    db.commit()

    return {"message": "Prerequisite added"}


@router.delete("/concepts/{concept_id}/prerequisites/{prereq_concept_id}")
def remove_prerequisite(
    concept_id: int,
    prereq_concept_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """Remove a prerequisite from a concept (admin only)."""
    prereq_link = db.query(ConceptPrerequisite).filter(
        ConceptPrerequisite.concept_id == concept_id,
        ConceptPrerequisite.prereq_concept_id == prereq_concept_id,
    ).first()

    if not prereq_link:
        raise HTTPException(status_code=404, detail="Prerequisite not found")

    db.delete(prereq_link)
    db.commit()

    return {"message": "Prerequisite removed"}


@router.get("/concepts/{concept_id}/prerequisites", response_model=List[ConceptResponse])
def get_prerequisites(concept_id: int, db: Session = Depends(get_db)):
    """Get all prerequisites for a concept."""
    concept = db.query(Concept).filter(Concept.id == concept_id).first()
    if not concept:
        raise HTTPException(status_code=404, detail="Concept not found")

    prereq_ids = [p.prereq_concept_id for p in concept.prerequisites]
    return db.query(Concept).filter(Concept.id.in_(prereq_ids)).all()


@router.get("/concepts/{concept_id}/prerequisites/tree", response_model=List[ConceptResponse])
def get_prerequisites_tree(concept_id: int, db: Session = Depends(get_db)):
    """Get all prerequisites recursively (full tree)."""
    concept = db.query(Concept).filter(Concept.id == concept_id).first()
    if not concept:
        raise HTTPException(status_code=404, detail="Concept not found")

    # BFS to get all prerequisites
    visited = set()
    queue = [concept_id]
    all_prereqs = []

    while queue:
        current_id = queue.pop(0)
        if current_id in visited:
            continue
        visited.add(current_id)

        prereqs = db.query(ConceptPrerequisite).filter(
            ConceptPrerequisite.concept_id == current_id
        ).all()

        for p in prereqs:
            if p.prereq_concept_id not in visited:
                queue.append(p.prereq_concept_id)
                prereq_concept = db.query(Concept).filter(
                    Concept.id == p.prereq_concept_id
                ).first()
                if prereq_concept:
                    all_prereqs.append(prereq_concept)

    return all_prereqs
