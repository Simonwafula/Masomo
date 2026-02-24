"""
Learning Engine - Core adaptive learning algorithms.
"""

from collections import deque
from typing import Optional

from django.db.models import Q
from django.utils import timezone

from content.models import Question, QuestionConcept
from curriculum.models import Concept, ConceptPrerequisite

from .models import DiagnosticSession, LearningPath, Mastery, StudentResponse

# Constants
MASTERY_THRESHOLD = 0.7  # Concept is "mastered" above this score
BASE_DELTA = 0.1  # Base mastery change per question
MIN_DIAGNOSTIC_QUESTIONS = 10
MAX_DIAGNOSTIC_QUESTIONS = 20


class LearningEngine:
    """Core learning engine with adaptive algorithms."""

    def update_mastery(
        self,
        student_id: int,
        question: Question,
        is_correct: bool,
        is_skip: bool,
    ) -> list[Mastery]:
        """
        Update mastery scores for concepts associated with a question.

        Formula: mastery += delta * (0.5 + difficulty/10)
        - Correct answers increase mastery
        - Wrong/skip answers decrease mastery
        - Harder questions have bigger impact
        """
        updated_masteries = []

        for qc in question.question_concepts.all():
            concept = qc.concept
            mastery, created = Mastery.objects.get_or_create(
                student_id=student_id,
                concept=concept,
                defaults={"mastery_score": 0.5},
            )

            # Calculate delta based on difficulty
            difficulty_multiplier = 0.5 + (question.difficulty / 10)
            delta = BASE_DELTA * difficulty_multiplier

            if is_correct:
                mastery.mastery_score = min(1.0, mastery.mastery_score + delta)
                mastery.correct_streak += 1
            else:
                mastery.mastery_score = max(0.0, mastery.mastery_score - delta)
                mastery.correct_streak = 0

            mastery.attempts_count += 1
            mastery.last_practiced_at = timezone.now()
            mastery.save()

            updated_masteries.append(mastery)

        return updated_masteries

    def adjust_difficulty(self, current_difficulty: int, was_correct: bool) -> int:
        """
        Adjust diagnostic difficulty based on answer correctness.
        Step up by 1 on correct, step down by 2 on incorrect.
        """
        if was_correct:
            return min(10, current_difficulty + 1)
        else:
            return max(1, current_difficulty - 2)

    def get_next_diagnostic_question(
        self,
        session: DiagnosticSession,
    ) -> Optional[Question]:
        """
        Get the next adaptive question for a diagnostic session.
        Uses current difficulty level and avoids already-answered questions.
        """
        # Check if we've reached max questions
        if session.questions_count >= MAX_DIAGNOSTIC_QUESTIONS:
            return None

        # Check if we have enough questions and good coverage
        if session.questions_count >= MIN_DIAGNOSTIC_QUESTIONS:
            # Could add more sophisticated stopping criteria here
            pass

        # Get already answered question IDs
        answered_ids = StudentResponse.objects.filter(
            session=session,
        ).values_list("question_id", flat=True)

        # Find questions at current difficulty level
        # Allow +/- 2 difficulty range
        min_diff = max(1, session.current_difficulty - 2)
        max_diff = min(10, session.current_difficulty + 2)

        question = Question.objects.filter(
            subject=session.subject,
            is_diagnostic=True,
            is_active=True,
            difficulty__gte=min_diff,
            difficulty__lte=max_diff,
        ).exclude(
            id__in=answered_ids,
        ).order_by("?").first()

        # If no questions at current difficulty, expand range
        if question is None:
            question = Question.objects.filter(
                subject=session.subject,
                is_diagnostic=True,
                is_active=True,
            ).exclude(
                id__in=answered_ids,
            ).order_by("?").first()

        return question

    def _expand_prerequisites(self, concept_ids: list[int]) -> set[int]:
        """
        Expand a list of concept IDs to include all prerequisites (BFS).
        Returns a set of all concept IDs including the original ones.
        """
        all_concepts = set(concept_ids)
        queue = deque(concept_ids)

        while queue:
            concept_id = queue.popleft()
            prereq_ids = ConceptPrerequisite.objects.filter(
                concept_id=concept_id,
            ).values_list("prerequisite_id", flat=True)

            for prereq_id in prereq_ids:
                if prereq_id not in all_concepts:
                    all_concepts.add(prereq_id)
                    queue.append(prereq_id)

        return all_concepts

    def _topological_sort(self, concept_ids: set[int]) -> list[int]:
        """
        Topologically sort concepts so prerequisites come before dependents.
        Uses Kahn's algorithm.
        """
        # Build adjacency list and in-degree count
        in_degree = {cid: 0 for cid in concept_ids}
        adjacency = {cid: [] for cid in concept_ids}

        prereqs = ConceptPrerequisite.objects.filter(
            concept_id__in=concept_ids,
            prerequisite_id__in=concept_ids,
        )

        for prereq in prereqs:
            adjacency[prereq.prerequisite_id].append(prereq.concept_id)
            in_degree[prereq.concept_id] += 1

        # Start with concepts that have no prerequisites
        queue = deque([cid for cid, degree in in_degree.items() if degree == 0])
        sorted_list = []

        while queue:
            concept_id = queue.popleft()
            sorted_list.append(concept_id)

            for dependent_id in adjacency[concept_id]:
                in_degree[dependent_id] -= 1
                if in_degree[dependent_id] == 0:
                    queue.append(dependent_id)

        return sorted_list

    def generate_learning_path(
        self,
        student_id: int,
        subject_id: int,
    ) -> dict:
        """
        Generate a learning path for a student in a subject.
        1. Find weak concepts (below mastery threshold)
        2. Expand to include prerequisites
        3. Topologically sort
        4. Return ordered learning path
        """
        # Get all concept IDs for this subject
        from curriculum.models import Strand

        strands = Strand.objects.filter(subject_id=subject_id)
        all_concept_ids = Concept.objects.filter(
            substrand__strand__in=strands,
            is_active=True,
        ).values_list("id", flat=True)

        # Get current mastery levels
        masteries = {
            m.concept_id: m.mastery_score
            for m in Mastery.objects.filter(
                student_id=student_id,
                concept_id__in=all_concept_ids,
            )
        }

        # Find weak concepts
        weak_concept_ids = [
            cid for cid in all_concept_ids
            if masteries.get(cid, 0.5) < MASTERY_THRESHOLD
        ]

        if not weak_concept_ids:
            return {
                "subject_id": subject_id,
                "total_concepts": 0,
                "concepts": [],
            }

        # Expand to include prerequisites
        expanded_ids = self._expand_prerequisites(weak_concept_ids)

        # Filter to only weak concepts (prerequisites might be mastered)
        weak_expanded = {
            cid for cid in expanded_ids
            if masteries.get(cid, 0.5) < MASTERY_THRESHOLD
        }

        # Topologically sort
        sorted_ids = self._topological_sort(weak_expanded)

        # Build response with concept details
        concepts = Concept.objects.filter(id__in=sorted_ids)
        concept_map = {c.id: c for c in concepts}

        path_concepts = []
        for i, cid in enumerate(sorted_ids):
            concept = concept_map.get(cid)
            if concept:
                path_concepts.append({
                    "concept_id": concept.id,
                    "concept_name": concept.name,
                    "concept_code": concept.code,
                    "mastery_score": masteries.get(cid, 0.5),
                    "order": i + 1,
                    "has_lesson": concept.lessons.filter(is_active=True).exists(),
                })

        # Store or update learning path
        path, created = LearningPath.objects.get_or_create(
            student_id=student_id,
            subject_id=subject_id,
            defaults={"concepts_order": sorted_ids},
        )
        if not created:
            path.concepts_order = sorted_ids
            path.current_index = 0
            path.is_active = True
            path.save()

        return {
            "subject_id": subject_id,
            "total_concepts": len(path_concepts),
            "concepts": path_concepts,
        }

    def generate_weakness_map(
        self,
        student_id: int,
        subject_id: int,
    ) -> dict:
        """
        Generate a weakness map showing all weak concepts with details.
        """
        from curriculum.models import Strand, Subject

        try:
            subject = Subject.objects.get(id=subject_id)
        except Subject.DoesNotExist:
            return {"error": "Subject not found"}

        strands = Strand.objects.filter(subject_id=subject_id).prefetch_related(
            "substrands__concepts",
        )

        all_concepts = []
        for strand in strands:
            for substrand in strand.substrands.all():
                for concept in substrand.concepts.filter(is_active=True):
                    all_concepts.append({
                        "concept": concept,
                        "strand_name": strand.name,
                        "substrand_name": substrand.name,
                    })

        concept_ids = [c["concept"].id for c in all_concepts]

        # Get mastery levels
        masteries = {
            m.concept_id: m.mastery_score
            for m in Mastery.objects.filter(
                student_id=student_id,
                concept_id__in=concept_ids,
            )
        }

        # Build weakness list
        weaknesses = []
        for c_data in all_concepts:
            concept = c_data["concept"]
            mastery_score = masteries.get(concept.id, 0.5)

            if mastery_score < MASTERY_THRESHOLD:
                # Find prerequisite gaps
                prereq_gaps = []
                for prereq in concept.prerequisites.all():
                    prereq_mastery = masteries.get(prereq.prerequisite_id, 0.5)
                    if prereq_mastery < MASTERY_THRESHOLD:
                        prereq_gaps.append({
                            "concept_id": prereq.prerequisite_id,
                            "concept_name": prereq.prerequisite.name,
                            "mastery_score": prereq_mastery,
                        })

                weaknesses.append({
                    "concept_id": concept.id,
                    "concept_name": concept.name,
                    "concept_code": concept.code,
                    "mastery_score": mastery_score,
                    "strand_name": c_data["strand_name"],
                    "substrand_name": c_data["substrand_name"],
                    "prerequisite_gaps": prereq_gaps,
                })

        # Sort by mastery score (lowest first)
        weaknesses.sort(key=lambda x: x["mastery_score"])

        return {
            "subject_id": subject_id,
            "subject_name": subject.name,
            "total_concepts": len(all_concepts),
            "weak_concepts_count": len(weaknesses),
            "weaknesses": weaknesses,
        }

    def get_practice_questions(
        self,
        student_id: int,
        concept_id: int,
        count: int = 5,
    ) -> list[Question]:
        """
        Get practice questions for a specific concept.
        Prioritizes questions the student hasn't answered recently.
        """
        # Get recently answered question IDs
        recent_answered = StudentResponse.objects.filter(
            student_id=student_id,
            question__question_concepts__concept_id=concept_id,
        ).order_by("-created_at")[:20].values_list("question_id", flat=True)

        # First try to get questions not recently answered
        questions = list(Question.objects.filter(
            question_concepts__concept_id=concept_id,
            is_active=True,
        ).exclude(
            id__in=recent_answered,
        ).order_by("?")[:count])

        # If not enough, include some recently answered
        if len(questions) < count:
            remaining = count - len(questions)
            more_questions = Question.objects.filter(
                question_concepts__concept_id=concept_id,
                is_active=True,
            ).exclude(
                id__in=[q.id for q in questions],
            ).order_by("?")[:remaining]
            questions.extend(more_questions)

        return questions
