"""
Unit tests for the Learning Engine.
"""
import pytest
from app.services.learning_engine import LearningEngine, MASTERY_THRESHOLD, BASE_DELTA
from app.models.learning import Mastery


class TestMasteryUpdate:
    """Tests for mastery score calculation."""

    def test_correct_answer_increases_mastery(self, db, sample_student, sample_questions):
        """Test that a correct answer increases mastery score."""
        engine = LearningEngine(db)
        question = sample_questions[0]

        # Initial mastery should not exist
        initial_mastery = db.query(Mastery).filter(
            Mastery.student_id == sample_student.id
        ).first()
        assert initial_mastery is None

        # Submit correct answer
        masteries = engine.update_mastery(
            student_id=sample_student.id,
            question=question,
            is_correct=True,
            is_skip=False,
        )

        assert len(masteries) == 1
        mastery = masteries[0]
        assert mastery.mastery_score > 0.5  # Started at 0.5, should increase
        assert mastery.attempts_count == 1
        assert mastery.correct_streak == 1

    def test_incorrect_answer_decreases_mastery(self, db, sample_student, sample_questions):
        """Test that an incorrect answer decreases mastery score."""
        engine = LearningEngine(db)
        question = sample_questions[0]

        # First, create initial mastery with correct answer
        engine.update_mastery(sample_student.id, question, True, False)

        # Get mastery after correct answer
        mastery_after_correct = db.query(Mastery).filter(
            Mastery.student_id == sample_student.id
        ).first()
        score_after_correct = mastery_after_correct.mastery_score

        # Submit incorrect answer
        engine.update_mastery(sample_student.id, question, False, False)

        db.refresh(mastery_after_correct)
        assert mastery_after_correct.mastery_score < score_after_correct
        assert mastery_after_correct.correct_streak == 0

    def test_skip_treated_as_incorrect(self, db, sample_student, sample_questions):
        """Test that skipping (I don't know) is treated as incorrect."""
        engine = LearningEngine(db)
        question = sample_questions[0]

        # Create initial mastery
        engine.update_mastery(sample_student.id, question, True, False)
        mastery = db.query(Mastery).filter(
            Mastery.student_id == sample_student.id
        ).first()
        score_before = mastery.mastery_score

        # Skip question
        engine.update_mastery(sample_student.id, question, False, True)

        db.refresh(mastery)
        assert mastery.mastery_score < score_before
        assert mastery.correct_streak == 0

    def test_mastery_bounded_at_one(self, db, sample_student, sample_questions):
        """Test that mastery score is capped at 1.0."""
        engine = LearningEngine(db)
        question = sample_questions[0]

        # Submit many correct answers
        for _ in range(20):
            engine.update_mastery(sample_student.id, question, True, False)

        mastery = db.query(Mastery).filter(
            Mastery.student_id == sample_student.id
        ).first()
        assert mastery.mastery_score <= 1.0

    def test_mastery_bounded_at_zero(self, db, sample_student, sample_questions):
        """Test that mastery score is floored at 0.0."""
        engine = LearningEngine(db)
        question = sample_questions[0]

        # Submit many incorrect answers
        for _ in range(20):
            engine.update_mastery(sample_student.id, question, False, False)

        mastery = db.query(Mastery).filter(
            Mastery.student_id == sample_student.id
        ).first()
        assert mastery.mastery_score >= 0.0

    def test_difficulty_affects_delta(self, db, sample_student, sample_questions):
        """Test that question difficulty affects mastery change."""
        engine = LearningEngine(db)

        # Get easy question (difficulty 2) and hard question (difficulty 10)
        easy_q = next(q for q in sample_questions if q.difficulty == 2)
        hard_q = next(q for q in sample_questions if q.difficulty == 10)

        # Create separate masteries by using different concepts
        engine.update_mastery(sample_student.id, easy_q, True, False)
        engine.update_mastery(sample_student.id, hard_q, True, False)

        # Hard question should give bigger increase
        masteries = db.query(Mastery).filter(
            Mastery.student_id == sample_student.id
        ).all()

        # Both started at 0.5, hard question should have higher score
        scores = {m.concept_id: m.mastery_score for m in masteries}

        easy_concept_id = easy_q.question_concepts[0].concept_id
        hard_concept_id = hard_q.question_concepts[0].concept_id

        assert scores[hard_concept_id] > scores[easy_concept_id]


class TestPrerequisiteExpansion:
    """Tests for prerequisite expansion algorithm."""

    def test_expands_direct_prerequisites(self, db, sample_concepts):
        """Test that direct prerequisites are included."""
        engine = LearningEngine(db)
        c1, c2, c3 = sample_concepts

        # c3 depends on c2
        all_concepts = engine._expand_prerequisites([c3.id])

        assert c3.id in all_concepts
        assert c2.id in all_concepts  # Direct prerequisite

    def test_expands_transitive_prerequisites(self, db, sample_concepts):
        """Test that transitive prerequisites are included."""
        engine = LearningEngine(db)
        c1, c2, c3 = sample_concepts

        # c3 -> c2 -> c1 chain
        all_concepts = engine._expand_prerequisites([c3.id])

        assert c3.id in all_concepts
        assert c2.id in all_concepts
        assert c1.id in all_concepts  # Transitive prerequisite

    def test_handles_no_prerequisites(self, db, sample_concepts):
        """Test handling of concepts with no prerequisites."""
        engine = LearningEngine(db)
        c1, c2, c3 = sample_concepts

        # c1 has no prerequisites
        all_concepts = engine._expand_prerequisites([c1.id])

        assert c1.id in all_concepts
        assert len(all_concepts) == 1


class TestTopologicalSort:
    """Tests for topological sorting of concepts."""

    def test_prerequisites_come_first(self, db, sample_concepts):
        """Test that prerequisites appear before dependent concepts."""
        engine = LearningEngine(db)
        c1, c2, c3 = sample_concepts

        concept_ids = {c1.id, c2.id, c3.id}
        sorted_list = engine._topological_sort(concept_ids)

        # c1 should come before c2, c2 should come before c3
        idx1 = sorted_list.index(c1.id)
        idx2 = sorted_list.index(c2.id)
        idx3 = sorted_list.index(c3.id)

        assert idx1 < idx2 < idx3

    def test_all_concepts_included(self, db, sample_concepts):
        """Test that all concepts are included in sorted output."""
        engine = LearningEngine(db)
        c1, c2, c3 = sample_concepts

        concept_ids = {c1.id, c2.id, c3.id}
        sorted_list = engine._topological_sort(concept_ids)

        assert len(sorted_list) == 3
        assert set(sorted_list) == concept_ids


class TestLearningPathGeneration:
    """Tests for learning path generation."""

    def test_generates_path_for_weak_concepts(self, db, sample_student, sample_concepts, sample_questions):
        """Test that learning path is generated for weak concepts."""
        engine = LearningEngine(db)
        c1, c2, c3 = sample_concepts

        # Create weak mastery for c3
        mastery = Mastery(
            student_id=sample_student.id,
            concept_id=c3.id,
            mastery_score=0.3,  # Below threshold
        )
        db.add(mastery)
        db.commit()

        # Get subject from question
        subject_id = sample_questions[0].subject_id

        path = engine.generate_learning_path(sample_student.id, subject_id)

        assert path["total_concepts"] > 0
        # Should include c3 and its prerequisites (c1, c2)
        concept_ids = [c["concept_id"] for c in path["concepts"]]
        assert c3.id in concept_ids

    def test_empty_path_when_all_mastered(self, db, sample_student, sample_concepts, sample_questions):
        """Test that empty path is returned when all concepts are mastered."""
        engine = LearningEngine(db)

        # Create high mastery for all concepts
        for concept in sample_concepts:
            mastery = Mastery(
                student_id=sample_student.id,
                concept_id=concept.id,
                mastery_score=0.9,  # Above threshold
            )
            db.add(mastery)
        db.commit()

        subject_id = sample_questions[0].subject_id
        path = engine.generate_learning_path(sample_student.id, subject_id)

        assert path["total_concepts"] == 0


class TestWeaknessMap:
    """Tests for weakness map generation."""

    def test_identifies_weak_concepts(self, db, sample_student, sample_concepts, sample_questions):
        """Test that weak concepts are correctly identified."""
        engine = LearningEngine(db)
        c1, c2, c3 = sample_concepts

        # c1 is strong, c2 and c3 are weak
        db.add(Mastery(student_id=sample_student.id, concept_id=c1.id, mastery_score=0.9))
        db.add(Mastery(student_id=sample_student.id, concept_id=c2.id, mastery_score=0.4))
        db.add(Mastery(student_id=sample_student.id, concept_id=c3.id, mastery_score=0.2))
        db.commit()

        subject_id = sample_questions[0].subject_id
        weakness_map = engine.generate_weakness_map(sample_student.id, subject_id)

        weak_ids = [w["concept_id"] for w in weakness_map["weaknesses"]]

        assert c1.id not in weak_ids  # Strong
        assert c2.id in weak_ids  # Weak
        assert c3.id in weak_ids  # Weak

    def test_includes_prerequisite_gaps(self, db, sample_student, sample_concepts, sample_questions):
        """Test that prerequisite gaps are included in weakness map."""
        engine = LearningEngine(db)
        c1, c2, c3 = sample_concepts

        # Both c2 (prerequisite) and c3 are weak
        db.add(Mastery(student_id=sample_student.id, concept_id=c2.id, mastery_score=0.3))
        db.add(Mastery(student_id=sample_student.id, concept_id=c3.id, mastery_score=0.2))
        db.commit()

        subject_id = sample_questions[0].subject_id
        weakness_map = engine.generate_weakness_map(sample_student.id, subject_id)

        # Find c3 in weaknesses
        c3_weakness = next(w for w in weakness_map["weaknesses"] if w["concept_id"] == c3.id)

        # Should identify c2 as a prerequisite gap
        assert len(c3_weakness["prerequisite_gaps"]) > 0
