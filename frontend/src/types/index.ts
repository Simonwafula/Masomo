export interface User {
  id: number;
  email: string;
  full_name: string;
  role: 'student' | 'teacher' | 'parent' | 'admin';
  is_active: boolean;
  created_at: string;
}

export interface StudentProfile {
  id: number;
  user_id: number;
  curriculum_id: number | null;
  grade_id: number | null;
  language_preference: string;
  exam_date: string | null;
  onboarding_completed: boolean;
}

export interface Curriculum {
  id: number;
  name: string;
  code: string;
  description: string | null;
  country: string;
}

export interface Subject {
  id: number;
  curriculum_id: number;
  name: string;
  code: string;
  description: string | null;
}

export interface Grade {
  id: number;
  curriculum_id: number;
  name: string;
  level: number;
  description: string | null;
}

export interface Concept {
  id: number;
  substrand_id: number;
  name: string;
  code: string;
  description: string | null;
  order: number;
}

export interface Question {
  id: number;
  stem: string;
  options: string[] | null;
  question_type: 'multiple_choice' | 'true_false' | 'short_answer' | 'fill_in_blank';
  difficulty: number;
}

export interface Assessment {
  id: number;
  student_id: number;
  assessment_type: 'diagnostic' | 'practice' | 'retest';
  subject_id: number | null;
  concept_id: number | null;
  status: string;
  total_questions: number;
  correct_count: number;
  score: number | null;
}

export interface AttemptResponse {
  id: number;
  question_id: number;
  response: string | null;
  is_correct: boolean;
  is_skip: boolean;
  correct_answer: string;
  solution_explanation: string | null;
  created_at: string;
}

export interface MasteryItem {
  id: number;
  concept_id: number;
  concept_name: string;
  mastery_score: number;
  confidence: number;
  attempts_count: number;
  last_seen: string | null;
}

export interface WeaknessItem {
  concept_id: number;
  concept_name: string;
  strand_name: string;
  substrand_name: string;
  mastery_score: number;
  attempts_count: number;
  prerequisite_gaps: string[];
}

export interface LearningPathItem {
  concept_id: number;
  concept_name: string;
  mastery_score: number;
  has_lesson: boolean;
  prerequisites_met: boolean;
}

export interface Lesson {
  id: number;
  concept_id: number;
  concept_name: string;
  title: string;
  markdown_body: string;
  language: string;
}

export interface NextActivity {
  activity_type: 'lesson' | 'practice' | 'retest' | 'completed' | 'review';
  concept_id?: number;
  concept_name?: string;
  message: string;
}
