"""
Learning Engine Service

Implements the rule-based MVP algorithms for:
- Diagnostic question selection
- Mastery score updates
- Learning path generation
- Next activity recommendations
"""
from typing import List, Dict, Tuple, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.curriculum import Concept, ConceptPrerequisite, Substrand, Strand
from app.models.content import Question, QuestionConcept, Lesson, LessonStatus
from app.models.learning import Assessment, AssessmentItem, Attempt, Mastery
from app.models.user import StudentProfile


# Constants
MASTERY_THRESHOLD = 0.7  # Consider mastered if >= 70%
BASE_DELTA = 0.1  # Base mastery change per attempt
MIN_DIAGNOSTIC_QUESTIONS = 15
MAX_DIAGNOSTIC_QUESTIONS = 30
PRACTICE_SET_SIZE = 5


class LearningEngine:
    """Core learning engine implementing adaptive algorithms."""

    def __init__(self, db: Session):
        self.db = db

    # ============ DIAGNOSTIC SELECTION ============

    def create_diagnostic_assessment(
        self,
        student: StudentProfile,
        subject_id: int,
    ) -> Assessment:
        """Create a diagnostic assessment with adaptively selected questions."""
        # Create assessment record
        assessment = Assessment(
            student_id=student.id,
            assessment_type="diagnostic",
            subject_id=subject_id,
            status="in_progress",
        )
        self.db.add(assessment)
        self.db.flush()

        # Get all questions for this subject and grade
        questions = self._get_available_questions(subject_id, student.grade_id)

        # Select initial questions - aim for coverage across strands
        selected = self._select_diagnostic_questions(questions, student.grade_id)

        # Add to assessment
        for i, question in enumerate(selected):
            item = AssessmentItem(
                assessment_id=assessment.id,
                question_id=question.id,
                order=i + 1,
            )
            self.db.add(item)

        assessment.total_questions = len(selected)
        self.db.commit()

        return assessment

    def _get_available_questions(
        self,
        subject_id: int,
        grade_id: int,
    ) -> List[Question]:
        """Get all available questions for a subject and grade."""
        return self.db.query(Question).filter(
            Question.subject_id == subject_id,
            Question.grade_id == grade_id,
        ).all()

    def _select_diagnostic_questions(
        self,
        questions: List[Question],
        grade_id: int,
    ) -> List[Question]:
        """Select questions for diagnostic test ensuring strand coverage."""
        if not questions:
            return []

        # Group questions by strand (via concept -> substrand -> strand)
        strand_questions: Dict[int, List[Question]] = {}

        for q in questions:
            # Get strand through concept chain
            for qc in q.question_concepts:
                concept = self.db.query(Concept).filter(Concept.id == qc.concept_id).first()
                if concept:
                    substrand = self.db.query(Substrand).filter(
                        Substrand.id == concept.substrand_id
                    ).first()
                    if substrand:
                        strand_id = substrand.strand_id
                        if strand_id not in strand_questions:
                            strand_questions[strand_id] = []
                        strand_questions[strand_id].append(q)
                        break

        # Select questions balancing across strands and difficulties
        selected = []
        difficulties_per_strand = {1: 2, 2: 2, 3: 2, 4: 2, 5: 2, 6: 1, 7: 1, 8: 1, 9: 1, 10: 1}

        for strand_id, strand_qs in strand_questions.items():
            # Group by difficulty
            by_difficulty: Dict[int, List[Question]] = {}
            for q in strand_qs:
                d = q.difficulty
                if d not in by_difficulty:
                    by_difficulty[d] = []
                by_difficulty[d].append(q)

            # Select from each difficulty level
            for diff, count in difficulties_per_strand.items():
                if diff in by_difficulty:
                    available = by_difficulty[diff]
                    selected.extend(available[:count])

        # Ensure we have enough questions
        if len(selected) < MIN_DIAGNOSTIC_QUESTIONS:
            # Add more questions randomly
            remaining = [q for q in questions if q not in selected]
            needed = MIN_DIAGNOSTIC_QUESTIONS - len(selected)
            selected.extend(remaining[:needed])

        # Cap at max
        return selected[:MAX_DIAGNOSTIC_QUESTIONS]

    def get_next_diagnostic_question(
        self,
        assessment: Assessment,
        recent_correct: int,
        recent_wrong: int,
    ) -> Optional[Question]:
        """
        Get next question adapting to performance.
        - If 2+ correct in a row: step up difficulty
        - If wrong or skip: step down difficulty
        """
        # Get answered questions
        answered_ids = self.db.query(Attempt.question_id).filter(
            Attempt.assessment_id == assessment.id
        ).all()
        answered_ids = [a[0] for a in answered_ids]

        # Get remaining questions in assessment
        remaining_items = self.db.query(AssessmentItem).filter(
            AssessmentItem.assessment_id == assessment.id,
            ~AssessmentItem.question_id.in_(answered_ids) if answered_ids else True,
        ).all()

        if not remaining_items:
            return None

        remaining_questions = [
            self.db.query(Question).filter(Question.id == item.question_id).first()
            for item in remaining_items
        ]
        remaining_questions = [q for q in remaining_questions if q]

        if not remaining_questions:
            return None

        # Determine target difficulty
        current_avg_difficulty = 5  # Start at medium

        if answered_ids:
            recent_attempts = self.db.query(Attempt).filter(
                Attempt.assessment_id == assessment.id
            ).order_by(Attempt.created_at.desc()).limit(3).all()

            if recent_attempts:
                recent_qs = [
                    self.db.query(Question).filter(Question.id == a.question_id).first()
                    for a in recent_attempts
                ]
                current_avg_difficulty = sum(q.difficulty for q in recent_qs if q) / len(recent_qs)

        # Adjust target based on performance
        if recent_correct >= 2:
            target_difficulty = min(10, current_avg_difficulty + 2)
        elif recent_wrong >= 1:
            target_difficulty = max(1, current_avg_difficulty - 2)
        else:
            target_difficulty = current_avg_difficulty

        # Find closest question to target difficulty
        remaining_questions.sort(key=lambda q: abs(q.difficulty - target_difficulty))

        return remaining_questions[0]

    # ============ MASTERY UPDATE ============

    def update_mastery(
        self,
        student_id: int,
        question: Question,
        is_correct: bool,
        is_skip: bool = False,
    ) -> List[Mastery]:
        """
        Update mastery scores for concepts related to the question.

        Formula:
        - delta = base_delta * (0.5 + difficulty/10)
        - Correct: mastery += delta (capped at 1.0)
        - Incorrect: mastery -= delta (floored at 0.0)
        - Skip (I don't know): treated as incorrect
        """
        updated_masteries = []

        # Get concepts for this question
        concept_ids = [qc.concept_id for qc in question.question_concepts]

        for concept_id in concept_ids:
            # Get or create mastery record
            mastery = self.db.query(Mastery).filter(
                Mastery.student_id == student_id,
                Mastery.concept_id == concept_id,
            ).first()

            if not mastery:
                mastery = Mastery(
                    student_id=student_id,
                    concept_id=concept_id,
                    mastery_score=0.5,  # Start at 50%
                    confidence=0.0,
                )
                self.db.add(mastery)
                self.db.flush()

            # Calculate delta
            difficulty_factor = 0.5 + question.difficulty / 10
            delta = BASE_DELTA * difficulty_factor

            # Update mastery score
            old_score = mastery.mastery_score
            if is_correct and not is_skip:
                mastery.mastery_score = min(1.0, mastery.mastery_score + delta)
                mastery.correct_streak += 1
            else:
                mastery.mastery_score = max(0.0, mastery.mastery_score - delta)
                mastery.correct_streak = 0

            # Update confidence based on consistency
            mastery.attempts_count += 1
            if mastery.attempts_count >= 3:
                # Calculate confidence from recent performance consistency
                recent_attempts = self.db.query(Attempt).join(
                    QuestionConcept,
                    Attempt.question_id == QuestionConcept.question_id
                ).filter(
                    Attempt.student_id == student_id,
                    QuestionConcept.concept_id == concept_id,
                ).order_by(Attempt.created_at.desc()).limit(5).all()

                if recent_attempts:
                    correct_count = sum(1 for a in recent_attempts if a.is_correct)
                    consistency = correct_count / len(recent_attempts)
                    # High confidence if consistently right or consistently wrong
                    mastery.confidence = abs(consistency - 0.5) * 2

            mastery.last_seen = datetime.utcnow()

            updated_masteries.append(mastery)

        self.db.commit()
        return updated_masteries

    # ============ WEAKNESS MAP ============

    def generate_weakness_map(
        self,
        student_id: int,
        subject_id: int,
    ) -> Dict:
        """Generate weakness map showing concepts below mastery threshold."""
        # Get all concepts for this subject
        concepts = self.db.query(Concept).join(
            Substrand
        ).join(
            Strand
        ).filter(
            Strand.subject_id == subject_id
        ).all()

        weaknesses = []

        for concept in concepts:
            # Get mastery for this concept
            mastery = self.db.query(Mastery).filter(
                Mastery.student_id == student_id,
                Mastery.concept_id == concept.id,
            ).first()

            mastery_score = mastery.mastery_score if mastery else 0.0
            attempts_count = mastery.attempts_count if mastery else 0

            # Check if weak
            if mastery_score < MASTERY_THRESHOLD:
                # Get prerequisite gaps
                prereq_gaps = self._get_prerequisite_gaps(student_id, concept.id)

                substrand = self.db.query(Substrand).filter(
                    Substrand.id == concept.substrand_id
                ).first()
                strand = self.db.query(Strand).filter(
                    Strand.id == substrand.strand_id
                ).first() if substrand else None

                weaknesses.append({
                    "concept_id": concept.id,
                    "concept_name": concept.name,
                    "strand_name": strand.name if strand else "",
                    "substrand_name": substrand.name if substrand else "",
                    "mastery_score": mastery_score,
                    "attempts_count": attempts_count,
                    "prerequisite_gaps": prereq_gaps,
                })

        # Sort by mastery score (weakest first)
        weaknesses.sort(key=lambda x: x["mastery_score"])

        return {
            "student_id": student_id,
            "subject_id": subject_id,
            "weaknesses": weaknesses,
            "total_weak_concepts": len(weaknesses),
        }

    def _get_prerequisite_gaps(
        self,
        student_id: int,
        concept_id: int,
    ) -> List[str]:
        """Get names of prerequisite concepts that are also weak."""
        gaps = []

        prereqs = self.db.query(ConceptPrerequisite).filter(
            ConceptPrerequisite.concept_id == concept_id
        ).all()

        for prereq in prereqs:
            prereq_concept = self.db.query(Concept).filter(
                Concept.id == prereq.prereq_concept_id
            ).first()

            if prereq_concept:
                mastery = self.db.query(Mastery).filter(
                    Mastery.student_id == student_id,
                    Mastery.concept_id == prereq_concept.id,
                ).first()

                if not mastery or mastery.mastery_score < MASTERY_THRESHOLD:
                    gaps.append(prereq_concept.name)

        return gaps

    # ============ LEARNING PATH GENERATION ============

    def generate_learning_path(
        self,
        student_id: int,
        subject_id: int,
    ) -> Dict:
        """
        Generate learning path by:
        1. Identifying weak concepts
        2. Expanding prerequisites recursively
        3. Topological sort (prerequisites first)
        """
        # Get weakness map
        weakness_map = self.generate_weakness_map(student_id, subject_id)
        weak_concept_ids = [w["concept_id"] for w in weakness_map["weaknesses"]]

        if not weak_concept_ids:
            return {
                "student_id": student_id,
                "subject_id": subject_id,
                "concepts": [],
                "total_concepts": 0,
                "mastered_count": 0,
            }

        # Expand prerequisites
        all_concepts_to_learn = self._expand_prerequisites(weak_concept_ids)

        # Topological sort
        sorted_concepts = self._topological_sort(all_concepts_to_learn)

        # Build path response
        path_items = []
        for concept_id in sorted_concepts:
            concept = self.db.query(Concept).filter(Concept.id == concept_id).first()
            if not concept:
                continue

            mastery = self.db.query(Mastery).filter(
                Mastery.student_id == student_id,
                Mastery.concept_id == concept_id,
            ).first()

            # Check if lesson exists
            has_lesson = self.db.query(Lesson).filter(
                Lesson.concept_id == concept_id,
                Lesson.status == LessonStatus.PUBLISHED,
            ).first() is not None

            # Check if prerequisites are met
            prereqs_met = self._check_prerequisites_met(student_id, concept_id)

            path_items.append({
                "concept_id": concept_id,
                "concept_name": concept.name,
                "mastery_score": mastery.mastery_score if mastery else 0.0,
                "has_lesson": has_lesson,
                "prerequisites_met": prereqs_met,
            })

        # Count mastered
        mastered_count = sum(
            1 for item in path_items
            if item["mastery_score"] >= MASTERY_THRESHOLD
        )

        return {
            "student_id": student_id,
            "subject_id": subject_id,
            "concepts": path_items,
            "total_concepts": len(path_items),
            "mastered_count": mastered_count,
        }

    def _expand_prerequisites(self, concept_ids: List[int]) -> set:
        """Recursively expand to include all prerequisites."""
        all_concepts = set(concept_ids)
        queue = list(concept_ids)

        while queue:
            current_id = queue.pop(0)

            prereqs = self.db.query(ConceptPrerequisite).filter(
                ConceptPrerequisite.concept_id == current_id
            ).all()

            for prereq in prereqs:
                if prereq.prereq_concept_id not in all_concepts:
                    all_concepts.add(prereq.prereq_concept_id)
                    queue.append(prereq.prereq_concept_id)

        return all_concepts

    def _topological_sort(self, concept_ids: set) -> List[int]:
        """Topological sort so prerequisites come first."""
        # Build adjacency list for concepts in our set
        in_degree = {cid: 0 for cid in concept_ids}
        graph = {cid: [] for cid in concept_ids}

        for concept_id in concept_ids:
            prereqs = self.db.query(ConceptPrerequisite).filter(
                ConceptPrerequisite.concept_id == concept_id
            ).all()

            for prereq in prereqs:
                if prereq.prereq_concept_id in concept_ids:
                    graph[prereq.prereq_concept_id].append(concept_id)
                    in_degree[concept_id] += 1

        # Kahn's algorithm
        queue = [cid for cid, degree in in_degree.items() if degree == 0]
        sorted_list = []

        while queue:
            current = queue.pop(0)
            sorted_list.append(current)

            for neighbor in graph[current]:
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)

        return sorted_list

    def _check_prerequisites_met(self, student_id: int, concept_id: int) -> bool:
        """Check if all prerequisites for a concept are mastered."""
        prereqs = self.db.query(ConceptPrerequisite).filter(
            ConceptPrerequisite.concept_id == concept_id
        ).all()

        for prereq in prereqs:
            mastery = self.db.query(Mastery).filter(
                Mastery.student_id == student_id,
                Mastery.concept_id == prereq.prereq_concept_id,
            ).first()

            if not mastery or mastery.mastery_score < MASTERY_THRESHOLD:
                return False

        return True

    # ============ PRACTICE & RETEST ============

    def create_practice_set(
        self,
        student_id: int,
        concept_id: int,
    ) -> Assessment:
        """Create a practice set for a specific concept."""
        # Get student
        student = self.db.query(StudentProfile).filter(
            StudentProfile.id == student_id
        ).first()

        # Get questions for this concept
        questions = self.db.query(Question).join(
            QuestionConcept
        ).filter(
            QuestionConcept.concept_id == concept_id,
            Question.grade_id == student.grade_id,
        ).all()

        # Select questions (varied difficulty)
        selected = self._select_practice_questions(questions)

        # Create assessment
        assessment = Assessment(
            student_id=student_id,
            assessment_type="practice",
            concept_id=concept_id,
            status="in_progress",
            total_questions=len(selected),
        )
        self.db.add(assessment)
        self.db.flush()

        for i, question in enumerate(selected):
            item = AssessmentItem(
                assessment_id=assessment.id,
                question_id=question.id,
                order=i + 1,
            )
            self.db.add(item)

        self.db.commit()
        return assessment

    def _select_practice_questions(self, questions: List[Question]) -> List[Question]:
        """Select questions for practice with varied difficulty."""
        if len(questions) <= PRACTICE_SET_SIZE:
            return questions

        # Sort by difficulty and select spread
        questions.sort(key=lambda q: q.difficulty)

        selected = []
        step = len(questions) // PRACTICE_SET_SIZE

        for i in range(PRACTICE_SET_SIZE):
            idx = min(i * step, len(questions) - 1)
            selected.append(questions[idx])

        return selected

    def create_retest(
        self,
        student_id: int,
        concept_id: int,
    ) -> Assessment:
        """Create a short retest to verify mastery."""
        # Similar to practice but shorter (3-5 questions)
        student = self.db.query(StudentProfile).filter(
            StudentProfile.id == student_id
        ).first()

        questions = self.db.query(Question).join(
            QuestionConcept
        ).filter(
            QuestionConcept.concept_id == concept_id,
            Question.grade_id == student.grade_id,
        ).all()

        # Select 3-5 medium-high difficulty questions
        questions.sort(key=lambda q: q.difficulty, reverse=True)
        selected = questions[:5]

        assessment = Assessment(
            student_id=student_id,
            assessment_type="retest",
            concept_id=concept_id,
            status="in_progress",
            total_questions=len(selected),
        )
        self.db.add(assessment)
        self.db.flush()

        for i, question in enumerate(selected):
            item = AssessmentItem(
                assessment_id=assessment.id,
                question_id=question.id,
                order=i + 1,
            )
            self.db.add(item)

        self.db.commit()
        return assessment

    # ============ NEXT ACTIVITY RECOMMENDATION ============

    def get_next_activity(
        self,
        student_id: int,
        subject_id: int,
    ) -> Dict:
        """
        Recommend next activity for student.

        Rules:
        - If any concept mastery < threshold: serve lesson + practice for weakest prereq chain
        - Else: serve mixed practice / exam mode
        """
        path = self.generate_learning_path(student_id, subject_id)

        if not path["concepts"]:
            return {
                "activity_type": "completed",
                "message": "Congratulations! You have mastered all concepts.",
            }

        # Find first concept with prerequisites met but not mastered
        for concept in path["concepts"]:
            if concept["mastery_score"] < MASTERY_THRESHOLD and concept["prerequisites_met"]:
                if concept["has_lesson"]:
                    return {
                        "activity_type": "lesson",
                        "concept_id": concept["concept_id"],
                        "concept_name": concept["concept_name"],
                        "message": f"Let's learn about {concept['concept_name']}",
                    }
                else:
                    return {
                        "activity_type": "practice",
                        "concept_id": concept["concept_id"],
                        "concept_name": concept["concept_name"],
                        "message": f"Practice time for {concept['concept_name']}",
                    }

        # All concepts either mastered or have unmet prerequisites
        # Find first concept with unmet prerequisites
        for concept in path["concepts"]:
            if not concept["prerequisites_met"]:
                # Find the unmet prerequisite
                prereqs = self.db.query(ConceptPrerequisite).filter(
                    ConceptPrerequisite.concept_id == concept["concept_id"]
                ).all()

                for prereq in prereqs:
                    prereq_concept = self.db.query(Concept).filter(
                        Concept.id == prereq.prereq_concept_id
                    ).first()

                    mastery = self.db.query(Mastery).filter(
                        Mastery.student_id == student_id,
                        Mastery.concept_id == prereq.prereq_concept_id,
                    ).first()

                    if not mastery or mastery.mastery_score < MASTERY_THRESHOLD:
                        return {
                            "activity_type": "lesson",
                            "concept_id": prereq_concept.id,
                            "concept_name": prereq_concept.name,
                            "message": f"First, let's master {prereq_concept.name}",
                        }

        return {
            "activity_type": "review",
            "message": "Great progress! Time for a review session.",
        }
