from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel


# Assessment
class AssessmentCreate(BaseModel):
    assessment_type: str  # diagnostic, practice, retest
    subject_id: Optional[int] = None
    concept_id: Optional[int] = None


class AssessmentResponse(BaseModel):
    id: int
    student_id: int
    assessment_type: str
    subject_id: Optional[int]
    concept_id: Optional[int]
    status: str
    total_questions: int
    correct_count: int
    score: Optional[float]
    started_at: datetime
    completed_at: Optional[datetime]

    class Config:
        from_attributes = True


# Attempt
class AttemptCreate(BaseModel):
    question_id: int
    assessment_id: Optional[int] = None
    response: Optional[str] = None
    is_skip: bool = False
    time_taken_seconds: Optional[int] = None
    hint_used: bool = False


class AttemptResponse(BaseModel):
    id: int
    question_id: int
    response: Optional[str]
    is_correct: bool
    is_skip: bool
    correct_answer: str
    solution_explanation: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


# Mastery
class MasteryResponse(BaseModel):
    id: int
    concept_id: int
    concept_name: str
    mastery_score: float
    confidence: float
    attempts_count: int
    last_seen: Optional[datetime]

    class Config:
        from_attributes = True


class MasteryUpdate(BaseModel):
    mastery_score: Optional[float] = None
    confidence: Optional[float] = None


# Learning Path
class ConceptInPath(BaseModel):
    concept_id: int
    concept_name: str
    mastery_score: float
    has_lesson: bool
    prerequisites_met: bool


class LearningPathResponse(BaseModel):
    student_id: int
    subject_id: int
    concepts: List[ConceptInPath]
    total_concepts: int
    mastered_count: int


# Weakness Map
class WeaknessItem(BaseModel):
    concept_id: int
    concept_name: str
    strand_name: str
    substrand_name: str
    mastery_score: float
    attempts_count: int
    prerequisite_gaps: List[str]


class WeaknessMapResponse(BaseModel):
    student_id: int
    subject_id: int
    weaknesses: List[WeaknessItem]
    total_weak_concepts: int
