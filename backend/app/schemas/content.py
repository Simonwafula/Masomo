from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel


# Lesson
class LessonCreate(BaseModel):
    concept_id: int
    title: str
    markdown_body: str
    language: str = "en"
    status: str = "draft"


class LessonUpdate(BaseModel):
    title: Optional[str] = None
    markdown_body: Optional[str] = None
    language: Optional[str] = None
    status: Optional[str] = None


class LessonResponse(BaseModel):
    id: int
    concept_id: int
    title: str
    markdown_body: str
    language: str
    status: str
    version: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Question
class QuestionCreate(BaseModel):
    subject_id: int
    grade_id: int
    question_type: str = "multiple_choice"
    difficulty: int = 5
    stem: str
    options: Optional[List[str]] = None
    correct_answer: str
    solution_explanation: Optional[str] = None
    language: str = "en"
    concept_ids: List[int] = []


class QuestionUpdate(BaseModel):
    question_type: Optional[str] = None
    difficulty: Optional[int] = None
    stem: Optional[str] = None
    options: Optional[List[str]] = None
    correct_answer: Optional[str] = None
    solution_explanation: Optional[str] = None
    language: Optional[str] = None
    concept_ids: Optional[List[int]] = None


class QuestionResponse(BaseModel):
    id: int
    subject_id: int
    grade_id: int
    question_type: str
    difficulty: int
    stem: str
    options: Optional[List[str]]
    correct_answer: str
    solution_explanation: Optional[str]
    language: str
    created_at: datetime
    concept_ids: List[int] = []

    class Config:
        from_attributes = True


class QuestionBulkImport(BaseModel):
    questions: List[QuestionCreate]
