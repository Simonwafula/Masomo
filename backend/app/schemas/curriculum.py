from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel


# Curriculum
class CurriculumCreate(BaseModel):
    name: str
    code: str
    description: Optional[str] = None
    country: str = "Kenya"


class CurriculumUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    description: Optional[str] = None
    country: Optional[str] = None


class CurriculumResponse(BaseModel):
    id: int
    name: str
    code: str
    description: Optional[str]
    country: str
    created_at: datetime

    class Config:
        from_attributes = True


# Subject
class SubjectCreate(BaseModel):
    curriculum_id: int
    name: str
    code: str
    description: Optional[str] = None


class SubjectUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    description: Optional[str] = None


class SubjectResponse(BaseModel):
    id: int
    curriculum_id: int
    name: str
    code: str
    description: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


# Grade
class GradeCreate(BaseModel):
    curriculum_id: int
    name: str
    level: int
    description: Optional[str] = None


class GradeUpdate(BaseModel):
    name: Optional[str] = None
    level: Optional[int] = None
    description: Optional[str] = None


class GradeResponse(BaseModel):
    id: int
    curriculum_id: int
    name: str
    level: int
    description: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


# Strand
class StrandCreate(BaseModel):
    subject_id: int
    grade_id: int
    name: str
    code: str
    description: Optional[str] = None
    order: int = 0


class StrandUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    description: Optional[str] = None
    order: Optional[int] = None


class StrandResponse(BaseModel):
    id: int
    subject_id: int
    grade_id: int
    name: str
    code: str
    description: Optional[str]
    order: int
    created_at: datetime

    class Config:
        from_attributes = True


# Substrand
class SubstrandCreate(BaseModel):
    strand_id: int
    name: str
    code: str
    description: Optional[str] = None
    order: int = 0


class SubstrandUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    description: Optional[str] = None
    order: Optional[int] = None


class SubstrandResponse(BaseModel):
    id: int
    strand_id: int
    name: str
    code: str
    description: Optional[str]
    order: int
    created_at: datetime

    class Config:
        from_attributes = True


# Concept
class ConceptCreate(BaseModel):
    substrand_id: int
    name: str
    code: str
    description: Optional[str] = None
    order: int = 0


class ConceptUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    description: Optional[str] = None
    order: Optional[int] = None


class ConceptResponse(BaseModel):
    id: int
    substrand_id: int
    name: str
    code: str
    description: Optional[str]
    order: int
    created_at: datetime

    class Config:
        from_attributes = True


# Concept Prerequisites
class ConceptPrerequisiteCreate(BaseModel):
    concept_id: int
    prereq_concept_id: int


class ConceptWithPrerequisites(BaseModel):
    id: int
    name: str
    code: str
    description: Optional[str]
    prerequisites: List["ConceptResponse"]
    dependent_concepts: List["ConceptResponse"]

    class Config:
        from_attributes = True
