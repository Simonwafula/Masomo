"""
Seed script for Masomo database.

Creates:
- CBC curriculum
- Math subject
- Grade 7
- 2 strands, 4 substrands, 12 concepts
- Prerequisite relationships
- 8+ lessons
- 100+ questions
- Demo users (admin, teacher, student)
"""
import os
import sys

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from datetime import datetime
from app.core.database import SessionLocal, engine, Base
from app.core.security import get_password_hash
from app.models.user import User, UserRole, StudentProfile, TeacherProfile
from app.models.curriculum import Curriculum, Subject, Grade, Strand, Substrand, Concept, ConceptPrerequisite
from app.models.content import Lesson, Question, QuestionConcept, LessonStatus, QuestionType


def create_tables():
    """Create all tables."""
    Base.metadata.create_all(bind=engine)
    print("Tables created.")


def seed_users(db):
    """Create demo users."""
    users = [
        {
            "email": "admin@masomo.co.ke",
            "password": "admin123",
            "full_name": "Admin User",
            "role": UserRole.ADMIN,
        },
        {
            "email": "teacher@masomo.co.ke",
            "password": "teacher123",
            "full_name": "Jane Mwangi",
            "role": UserRole.TEACHER,
        },
        {
            "email": "student@masomo.co.ke",
            "password": "student123",
            "full_name": "Brian Ochieng",
            "role": UserRole.STUDENT,
        },
    ]

    created_users = {}
    for user_data in users:
        existing = db.query(User).filter(User.email == user_data["email"]).first()
        if existing:
            created_users[user_data["role"]] = existing
            continue

        user = User(
            email=user_data["email"],
            hashed_password=get_password_hash(user_data["password"]),
            full_name=user_data["full_name"],
            role=user_data["role"],
        )
        db.add(user)
        db.flush()
        created_users[user_data["role"]] = user

        # Create profiles
        if user_data["role"] == UserRole.STUDENT:
            profile = StudentProfile(user_id=user.id)
            db.add(profile)
        elif user_data["role"] == UserRole.TEACHER:
            profile = TeacherProfile(user_id=user.id, school_name="Demo Secondary School")
            db.add(profile)

    db.commit()
    print(f"Created {len(users)} users.")
    return created_users


def seed_curriculum(db):
    """Create CBC curriculum structure."""
    # Curriculum
    curriculum = db.query(Curriculum).filter(Curriculum.code == "CBC").first()
    if not curriculum:
        curriculum = Curriculum(
            name="Competency Based Curriculum",
            code="CBC",
            description="Kenya's Competency Based Curriculum introduced in 2017",
            country="Kenya",
        )
        db.add(curriculum)
        db.flush()

    # Subject - Mathematics
    subject = db.query(Subject).filter(Subject.code == "MATH").first()
    if not subject:
        subject = Subject(
            curriculum_id=curriculum.id,
            name="Mathematics",
            code="MATH",
            description="Mathematics for CBC",
        )
        db.add(subject)
        db.flush()

    # Grade 7
    grade = db.query(Grade).filter(Grade.name == "Grade 7", Grade.curriculum_id == curriculum.id).first()
    if not grade:
        grade = Grade(
            curriculum_id=curriculum.id,
            name="Grade 7",
            level=7,
            description="Grade 7 (Junior Secondary)",
        )
        db.add(grade)
        db.flush()

    db.commit()
    print("Created curriculum, subject, and grade.")
    return curriculum, subject, grade


def seed_strands_and_concepts(db, subject, grade):
    """Create strands, substrands, and concepts."""

    # Strand 1: Numbers
    strand1 = Strand(
        subject_id=subject.id,
        grade_id=grade.id,
        name="Numbers",
        code="NUM",
        description="Number operations and properties",
        order=1,
    )
    db.add(strand1)
    db.flush()

    # Substrand 1.1: Whole Numbers
    ss1_1 = Substrand(
        strand_id=strand1.id,
        name="Whole Numbers",
        code="NUM-WN",
        description="Operations with whole numbers",
        order=1,
    )
    db.add(ss1_1)
    db.flush()

    # Concepts for Whole Numbers
    c1 = Concept(substrand_id=ss1_1.id, name="Place Value", code="NUM-WN-01", order=1,
                 description="Understanding place value in whole numbers up to millions")
    c2 = Concept(substrand_id=ss1_1.id, name="Addition of Whole Numbers", code="NUM-WN-02", order=2,
                 description="Adding whole numbers including regrouping")
    c3 = Concept(substrand_id=ss1_1.id, name="Subtraction of Whole Numbers", code="NUM-WN-03", order=3,
                 description="Subtracting whole numbers including borrowing")
    c4 = Concept(substrand_id=ss1_1.id, name="Multiplication of Whole Numbers", code="NUM-WN-04", order=4,
                 description="Multiplying whole numbers")
    db.add_all([c1, c2, c3, c4])
    db.flush()

    # Substrand 1.2: Fractions
    ss1_2 = Substrand(
        strand_id=strand1.id,
        name="Fractions",
        code="NUM-FR",
        description="Operations with fractions",
        order=2,
    )
    db.add(ss1_2)
    db.flush()

    c5 = Concept(substrand_id=ss1_2.id, name="Equivalent Fractions", code="NUM-FR-01", order=1,
                 description="Finding and identifying equivalent fractions")
    c6 = Concept(substrand_id=ss1_2.id, name="Adding Fractions with Like Denominators", code="NUM-FR-02", order=2,
                 description="Adding fractions that have the same denominator")
    c7 = Concept(substrand_id=ss1_2.id, name="Adding Fractions with Unlike Denominators", code="NUM-FR-03", order=3,
                 description="Adding fractions with different denominators using LCM")
    c8 = Concept(substrand_id=ss1_2.id, name="Subtracting Fractions", code="NUM-FR-04", order=4,
                 description="Subtracting fractions with like and unlike denominators")
    db.add_all([c5, c6, c7, c8])
    db.flush()

    # Strand 2: Algebra
    strand2 = Strand(
        subject_id=subject.id,
        grade_id=grade.id,
        name="Algebra",
        code="ALG",
        description="Algebraic expressions and equations",
        order=2,
    )
    db.add(strand2)
    db.flush()

    # Substrand 2.1: Algebraic Expressions
    ss2_1 = Substrand(
        strand_id=strand2.id,
        name="Algebraic Expressions",
        code="ALG-EXP",
        description="Working with algebraic expressions",
        order=1,
    )
    db.add(ss2_1)
    db.flush()

    c9 = Concept(substrand_id=ss2_1.id, name="Variables and Constants", code="ALG-EXP-01", order=1,
                 description="Understanding variables and constants in expressions")
    c10 = Concept(substrand_id=ss2_1.id, name="Simplifying Expressions", code="ALG-EXP-02", order=2,
                  description="Combining like terms to simplify expressions")
    db.add_all([c9, c10])
    db.flush()

    # Substrand 2.2: Linear Equations
    ss2_2 = Substrand(
        strand_id=strand2.id,
        name="Linear Equations",
        code="ALG-EQ",
        description="Solving linear equations",
        order=2,
    )
    db.add(ss2_2)
    db.flush()

    c11 = Concept(substrand_id=ss2_2.id, name="One-Step Equations", code="ALG-EQ-01", order=1,
                  description="Solving equations with one operation")
    c12 = Concept(substrand_id=ss2_2.id, name="Two-Step Equations", code="ALG-EQ-02", order=2,
                  description="Solving equations requiring two operations")
    db.add_all([c11, c12])
    db.flush()

    db.commit()

    concepts = [c1, c2, c3, c4, c5, c6, c7, c8, c9, c10, c11, c12]
    print(f"Created 2 strands, 4 substrands, and {len(concepts)} concepts.")
    return concepts


def seed_prerequisites(db, concepts):
    """Create prerequisite relationships between concepts."""
    c1, c2, c3, c4, c5, c6, c7, c8, c9, c10, c11, c12 = concepts

    prereqs = [
        # Addition depends on Place Value
        (c2.id, c1.id),
        # Subtraction depends on Place Value
        (c3.id, c1.id),
        # Multiplication depends on Addition
        (c4.id, c2.id),
        # Adding fractions with like denominators depends on Equivalent Fractions
        (c6.id, c5.id),
        # Adding fractions with unlike denominators depends on Adding with like denominators
        (c7.id, c6.id),
        # Subtracting fractions depends on Adding fractions (unlike)
        (c8.id, c7.id),
        # Simplifying expressions depends on Variables and Constants
        (c10.id, c9.id),
        # One-step equations depends on Simplifying Expressions and Addition
        (c11.id, c10.id),
        (c11.id, c2.id),
        # Two-step equations depends on One-step equations and Multiplication
        (c12.id, c11.id),
        (c12.id, c4.id),
    ]

    for concept_id, prereq_id in prereqs:
        existing = db.query(ConceptPrerequisite).filter(
            ConceptPrerequisite.concept_id == concept_id,
            ConceptPrerequisite.prereq_concept_id == prereq_id,
        ).first()
        if not existing:
            cp = ConceptPrerequisite(concept_id=concept_id, prereq_concept_id=prereq_id)
            db.add(cp)

    db.commit()
    print(f"Created {len(prereqs)} prerequisite relationships.")


def seed_lessons(db, concepts):
    """Create lessons for concepts."""
    c1, c2, c3, c4, c5, c6, c7, c8, c9, c10, c11, c12 = concepts

    lessons_data = [
        {
            "concept_id": c1.id,
            "title": "Understanding Place Value",
            "markdown_body": """# Place Value

## What is Place Value?

Place value tells us the value of each digit in a number based on its position.

## Example

In the number **5,432**:
- **5** is in the thousands place = 5,000
- **4** is in the hundreds place = 400
- **3** is in the tens place = 30
- **2** is in the ones place = 2

So: 5,432 = 5,000 + 400 + 30 + 2

## Practice Tip

When reading large numbers, group the digits into sets of three from right to left.

## Mini-Check

What is the place value of 7 in 47,823?
- The 7 is in the thousands place, so its value is 7,000.
""",
        },
        {
            "concept_id": c2.id,
            "title": "Adding Whole Numbers",
            "markdown_body": """# Adding Whole Numbers

## Step-by-Step Process

1. **Line up** the numbers by place value
2. **Add** each column starting from the right
3. **Regroup** (carry) when a column sum is 10 or more

## Example

Add 456 + 278:

```
  456
+ 278
-----
  734
```

- Ones: 6 + 8 = 14 (write 4, carry 1)
- Tens: 5 + 7 + 1 = 13 (write 3, carry 1)
- Hundreds: 4 + 2 + 1 = 7

**Answer: 734**

## Remember

Always check your work by adding in a different order!
""",
        },
        {
            "concept_id": c3.id,
            "title": "Subtracting Whole Numbers",
            "markdown_body": """# Subtracting Whole Numbers

## Step-by-Step Process

1. **Line up** the numbers by place value
2. **Subtract** each column starting from the right
3. **Borrow** (regroup) when the top digit is smaller

## Example

Subtract 524 - 168:

```
  524
- 168
-----
  356
```

- Ones: 4 - 8 (need to borrow) → 14 - 8 = 6
- Tens: 1 - 6 (need to borrow) → 11 - 6 = 5
- Hundreds: 4 - 1 = 3

**Answer: 356**

## Check Your Work

You can check by adding: 356 + 168 = 524 ✓
""",
        },
        {
            "concept_id": c5.id,
            "title": "Understanding Equivalent Fractions",
            "markdown_body": """# Equivalent Fractions

## What are Equivalent Fractions?

Equivalent fractions are different fractions that represent the **same value**.

## How to Find Equivalent Fractions

Multiply or divide both the numerator and denominator by the **same number**.

## Example

1/2 = 2/4 = 3/6 = 4/8

- 1/2 × 2/2 = 2/4
- 1/2 × 3/3 = 3/6
- 1/2 × 4/4 = 4/8

## Visual Representation

Imagine a pizza:
- 1/2 = half the pizza
- 2/4 = two quarters of the pizza
- Same amount of pizza!

## Key Rule

Whatever you do to the top, do to the bottom!
""",
        },
        {
            "concept_id": c6.id,
            "title": "Adding Fractions with Like Denominators",
            "markdown_body": """# Adding Fractions with Like Denominators

## The Simple Rule

When denominators are the same:
- **Add** the numerators
- **Keep** the denominator the same

## Example

2/5 + 1/5 = ?

- Add numerators: 2 + 1 = 3
- Keep denominator: 5
- Answer: **3/5**

## Another Example

3/8 + 2/8 = 5/8

## Remember

Only add the top numbers! The bottom stays the same because it tells us what size pieces we have.

## Simplify if Possible

4/6 + 2/6 = 6/6 = 1 (whole)
""",
        },
        {
            "concept_id": c7.id,
            "title": "Adding Fractions with Unlike Denominators",
            "markdown_body": """# Adding Fractions with Unlike Denominators

## Step-by-Step Process

1. **Find** a common denominator (LCD)
2. **Convert** each fraction to equivalent fractions
3. **Add** the numerators
4. **Simplify** if needed

## Example

Add 1/3 + 1/4:

1. LCD of 3 and 4 = 12
2. Convert:
   - 1/3 = 4/12 (multiply by 4/4)
   - 1/4 = 3/12 (multiply by 3/3)
3. Add: 4/12 + 3/12 = 7/12

**Answer: 7/12**

## Finding LCD

List multiples:
- 3: 3, 6, 9, **12**, 15...
- 4: 4, 8, **12**, 16...

The smallest common multiple is 12!
""",
        },
        {
            "concept_id": c9.id,
            "title": "Variables and Constants in Algebra",
            "markdown_body": """# Variables and Constants

## What is a Variable?

A **variable** is a letter that represents an unknown value.

Examples: x, y, n, a

## What is a Constant?

A **constant** is a fixed number that doesn't change.

Examples: 5, -3, 100

## Algebraic Expressions

An expression combines variables and constants with operations.

Examples:
- 3x + 5 (variable x, constant 5)
- 2a - 7 (variable a, constant 7)
- x + y + 10 (variables x and y, constant 10)

## Coefficients

The number in front of a variable is called a **coefficient**.

In 3x: the coefficient is 3

## Why Use Variables?

Variables let us write general rules and solve problems with unknown values!
""",
        },
        {
            "concept_id": c11.id,
            "title": "Solving One-Step Equations",
            "markdown_body": """# Solving One-Step Equations

## The Goal

Find the value of the variable that makes the equation true.

## The Golden Rule

Whatever you do to one side, **do the same to the other side**.

## Addition/Subtraction Equations

**Example 1:** x + 5 = 12
- Subtract 5 from both sides
- x + 5 - 5 = 12 - 5
- x = 7

**Example 2:** y - 3 = 10
- Add 3 to both sides
- y - 3 + 3 = 10 + 3
- y = 13

## Multiplication/Division Equations

**Example 3:** 4x = 20
- Divide both sides by 4
- 4x ÷ 4 = 20 ÷ 4
- x = 5

## Check Your Answer

Substitute back into the original equation!
- x + 5 = 12 → 7 + 5 = 12 ✓
""",
        },
    ]

    for lesson_data in lessons_data:
        existing = db.query(Lesson).filter(Lesson.concept_id == lesson_data["concept_id"]).first()
        if not existing:
            lesson = Lesson(
                concept_id=lesson_data["concept_id"],
                title=lesson_data["title"],
                markdown_body=lesson_data["markdown_body"],
                status=LessonStatus.PUBLISHED,
                language="en",
            )
            db.add(lesson)

    db.commit()
    print(f"Created {len(lessons_data)} lessons.")


def seed_questions(db, subject, grade, concepts):
    """Create 100+ questions tagged to concepts."""
    c1, c2, c3, c4, c5, c6, c7, c8, c9, c10, c11, c12 = concepts

    questions_data = []

    # Place Value Questions (c1) - 10 questions
    questions_data.extend([
        {"stem": "What is the place value of 5 in 15,234?", "options": ["5", "50", "500", "5,000"], "correct": "5,000", "concept": c1, "difficulty": 3},
        {"stem": "What is the place value of 8 in 82,456?", "options": ["8", "80", "800", "80,000"], "correct": "80,000", "concept": c1, "difficulty": 4},
        {"stem": "In the number 3,567, which digit is in the hundreds place?", "options": ["3", "5", "6", "7"], "correct": "5", "concept": c1, "difficulty": 2},
        {"stem": "What is 4,000 + 300 + 20 + 5 in standard form?", "options": ["4,325", "4,532", "4,235", "4,523"], "correct": "4,325", "concept": c1, "difficulty": 3},
        {"stem": "Which number has 7 in the tens place?", "options": ["7,123", "1,723", "1,273", "1,237"], "correct": "1,273", "concept": c1, "difficulty": 4},
        {"stem": "What is the value of 6 in 623,458?", "options": ["6", "6,000", "60,000", "600,000"], "correct": "600,000", "concept": c1, "difficulty": 5},
        {"stem": "Express 9,807 in expanded form", "options": ["9000+800+7", "9000+80+7", "900+800+7", "9000+800+70"], "correct": "9000+800+7", "concept": c1, "difficulty": 4},
        {"stem": "What digit is in the ten thousands place in 456,789?", "options": ["4", "5", "6", "7"], "correct": "5", "concept": c1, "difficulty": 5},
        {"stem": "Which number is greater: 45,678 or 45,687?", "options": ["45,678", "45,687", "They are equal", "Cannot tell"], "correct": "45,687", "concept": c1, "difficulty": 3},
        {"stem": "What is 30,000 + 400 + 50 + 2?", "options": ["30,452", "34,052", "34,502", "30,542"], "correct": "30,452", "concept": c1, "difficulty": 3},
    ])

    # Addition Questions (c2) - 10 questions
    questions_data.extend([
        {"stem": "What is 234 + 156?", "options": ["380", "390", "400", "410"], "correct": "390", "concept": c2, "difficulty": 2},
        {"stem": "Calculate: 567 + 433", "options": ["900", "1,000", "1,100", "990"], "correct": "1,000", "concept": c2, "difficulty": 3},
        {"stem": "What is 1,245 + 3,678?", "options": ["4,823", "4,923", "5,023", "4,913"], "correct": "4,923", "concept": c2, "difficulty": 4},
        {"stem": "Add: 8,456 + 2,544", "options": ["10,000", "11,000", "10,900", "10,100"], "correct": "11,000", "concept": c2, "difficulty": 4},
        {"stem": "What is 999 + 1?", "options": ["1,000", "999", "1,001", "100"], "correct": "1,000", "concept": c2, "difficulty": 2},
        {"stem": "Calculate: 4,567 + 5,433", "options": ["9,000", "10,000", "9,900", "10,100"], "correct": "10,000", "concept": c2, "difficulty": 5},
        {"stem": "What is 345 + 655?", "options": ["900", "1,000", "990", "1,010"], "correct": "1,000", "concept": c2, "difficulty": 3},
        {"stem": "Add: 12,345 + 7,655", "options": ["19,000", "20,000", "19,900", "20,100"], "correct": "20,000", "concept": c2, "difficulty": 5},
        {"stem": "What is 789 + 211?", "options": ["900", "1,000", "990", "1,100"], "correct": "1,000", "concept": c2, "difficulty": 3},
        {"stem": "Calculate: 3,456 + 1,544", "options": ["4,000", "5,000", "4,900", "5,100"], "correct": "5,000", "concept": c2, "difficulty": 4},
    ])

    # Subtraction Questions (c3) - 10 questions
    questions_data.extend([
        {"stem": "What is 500 - 234?", "options": ["266", "276", "256", "286"], "correct": "266", "concept": c3, "difficulty": 3},
        {"stem": "Calculate: 1,000 - 456", "options": ["544", "554", "534", "564"], "correct": "544", "concept": c3, "difficulty": 4},
        {"stem": "What is 5,000 - 2,345?", "options": ["2,655", "2,755", "2,555", "2,645"], "correct": "2,655", "concept": c3, "difficulty": 5},
        {"stem": "Subtract: 800 - 375", "options": ["425", "435", "415", "445"], "correct": "425", "concept": c3, "difficulty": 3},
        {"stem": "What is 1,234 - 567?", "options": ["667", "677", "657", "687"], "correct": "667", "concept": c3, "difficulty": 4},
        {"stem": "Calculate: 10,000 - 3,456", "options": ["6,544", "6,554", "6,444", "6,654"], "correct": "6,544", "concept": c3, "difficulty": 5},
        {"stem": "What is 700 - 289?", "options": ["411", "421", "401", "431"], "correct": "411", "concept": c3, "difficulty": 3},
        {"stem": "Subtract: 3,000 - 1,234", "options": ["1,766", "1,866", "1,666", "1,776"], "correct": "1,766", "concept": c3, "difficulty": 4},
        {"stem": "What is 456 - 178?", "options": ["278", "288", "268", "298"], "correct": "278", "concept": c3, "difficulty": 3},
        {"stem": "Calculate: 9,876 - 4,321", "options": ["5,555", "5,455", "5,655", "5,545"], "correct": "5,555", "concept": c3, "difficulty": 4},
    ])

    # Multiplication Questions (c4) - 8 questions
    questions_data.extend([
        {"stem": "What is 12 × 5?", "options": ["50", "55", "60", "65"], "correct": "60", "concept": c4, "difficulty": 2},
        {"stem": "Calculate: 23 × 4", "options": ["82", "92", "102", "72"], "correct": "92", "concept": c4, "difficulty": 3},
        {"stem": "What is 15 × 15?", "options": ["215", "225", "235", "245"], "correct": "225", "concept": c4, "difficulty": 4},
        {"stem": "Multiply: 34 × 7", "options": ["228", "238", "248", "218"], "correct": "238", "concept": c4, "difficulty": 3},
        {"stem": "What is 125 × 8?", "options": ["900", "1,000", "1,100", "800"], "correct": "1,000", "concept": c4, "difficulty": 5},
        {"stem": "Calculate: 45 × 12", "options": ["530", "540", "550", "560"], "correct": "540", "concept": c4, "difficulty": 5},
        {"stem": "What is 67 × 3?", "options": ["191", "201", "211", "181"], "correct": "201", "concept": c4, "difficulty": 3},
        {"stem": "Multiply: 89 × 11", "options": ["969", "979", "989", "959"], "correct": "979", "concept": c4, "difficulty": 5},
    ])

    # Equivalent Fractions Questions (c5) - 8 questions
    questions_data.extend([
        {"stem": "Which fraction is equivalent to 1/2?", "options": ["2/3", "3/6", "2/5", "4/6"], "correct": "3/6", "concept": c5, "difficulty": 2},
        {"stem": "What is 2/4 in simplest form?", "options": ["1/2", "1/4", "2/8", "4/8"], "correct": "1/2", "concept": c5, "difficulty": 2},
        {"stem": "Which fraction is equivalent to 3/4?", "options": ["6/8", "4/6", "5/8", "6/12"], "correct": "6/8", "concept": c5, "difficulty": 3},
        {"stem": "Find the missing number: 2/3 = ?/12", "options": ["6", "8", "4", "9"], "correct": "8", "concept": c5, "difficulty": 4},
        {"stem": "Which fraction is NOT equivalent to 1/3?", "options": ["2/6", "3/9", "4/12", "3/6"], "correct": "3/6", "concept": c5, "difficulty": 3},
        {"stem": "Simplify 8/12", "options": ["2/3", "4/6", "1/2", "3/4"], "correct": "2/3", "concept": c5, "difficulty": 4},
        {"stem": "What is 5/10 in simplest form?", "options": ["1/2", "1/5", "2/5", "1/10"], "correct": "1/2", "concept": c5, "difficulty": 2},
        {"stem": "Find the missing number: 3/5 = 9/?", "options": ["10", "15", "12", "20"], "correct": "15", "concept": c5, "difficulty": 4},
    ])

    # Adding Fractions (Like Denominators) Questions (c6) - 8 questions
    questions_data.extend([
        {"stem": "What is 1/5 + 2/5?", "options": ["3/5", "3/10", "2/5", "1/5"], "correct": "3/5", "concept": c6, "difficulty": 2},
        {"stem": "Calculate: 3/8 + 2/8", "options": ["5/8", "5/16", "1/8", "6/8"], "correct": "5/8", "concept": c6, "difficulty": 2},
        {"stem": "What is 2/7 + 4/7?", "options": ["6/7", "6/14", "4/7", "2/7"], "correct": "6/7", "concept": c6, "difficulty": 3},
        {"stem": "Add: 5/12 + 4/12", "options": ["9/12", "9/24", "1/12", "8/12"], "correct": "9/12", "concept": c6, "difficulty": 3},
        {"stem": "What is 1/6 + 3/6?", "options": ["4/6", "4/12", "2/6", "3/6"], "correct": "4/6", "concept": c6, "difficulty": 2},
        {"stem": "Calculate: 7/10 + 2/10", "options": ["9/10", "9/20", "5/10", "7/10"], "correct": "9/10", "concept": c6, "difficulty": 3},
        {"stem": "What is 3/9 + 5/9?", "options": ["8/9", "8/18", "2/9", "6/9"], "correct": "8/9", "concept": c6, "difficulty": 3},
        {"stem": "Add: 4/15 + 6/15", "options": ["10/15", "10/30", "2/15", "8/15"], "correct": "10/15", "concept": c6, "difficulty": 4},
    ])

    # Adding Fractions (Unlike Denominators) Questions (c7) - 10 questions
    questions_data.extend([
        {"stem": "What is 1/2 + 1/4?", "options": ["2/6", "3/4", "2/4", "1/4"], "correct": "3/4", "concept": c7, "difficulty": 3},
        {"stem": "Calculate: 1/3 + 1/6", "options": ["2/9", "1/2", "2/6", "1/3"], "correct": "1/2", "concept": c7, "difficulty": 4},
        {"stem": "What is 2/3 + 1/4?", "options": ["3/7", "11/12", "5/7", "7/12"], "correct": "11/12", "concept": c7, "difficulty": 5},
        {"stem": "Add: 1/2 + 1/3", "options": ["2/5", "5/6", "3/5", "2/6"], "correct": "5/6", "concept": c7, "difficulty": 4},
        {"stem": "What is 3/4 + 1/8?", "options": ["4/12", "7/8", "4/8", "5/8"], "correct": "7/8", "concept": c7, "difficulty": 4},
        {"stem": "Calculate: 2/5 + 1/10", "options": ["3/15", "1/2", "3/10", "2/10"], "correct": "1/2", "concept": c7, "difficulty": 5},
        {"stem": "What is 1/4 + 2/3?", "options": ["3/7", "11/12", "5/7", "7/12"], "correct": "11/12", "concept": c7, "difficulty": 5},
        {"stem": "Add: 5/6 + 1/3", "options": ["6/9", "7/6", "1", "4/6"], "correct": "7/6", "concept": c7, "difficulty": 6},
        {"stem": "What is 3/5 + 1/2?", "options": ["4/7", "11/10", "7/10", "4/10"], "correct": "11/10", "concept": c7, "difficulty": 6},
        {"stem": "Calculate: 1/6 + 1/4", "options": ["2/10", "5/12", "2/12", "1/5"], "correct": "5/12", "concept": c7, "difficulty": 5},
    ])

    # Subtracting Fractions Questions (c8) - 8 questions
    questions_data.extend([
        {"stem": "What is 3/4 - 1/4?", "options": ["2/4", "1/4", "4/4", "2/8"], "correct": "2/4", "concept": c8, "difficulty": 2},
        {"stem": "Calculate: 5/6 - 1/3", "options": ["4/6", "1/2", "2/6", "1/3"], "correct": "1/2", "concept": c8, "difficulty": 4},
        {"stem": "What is 7/8 - 3/8?", "options": ["4/8", "4/16", "10/8", "3/8"], "correct": "4/8", "concept": c8, "difficulty": 2},
        {"stem": "Subtract: 2/3 - 1/6", "options": ["1/3", "1/2", "3/6", "1/6"], "correct": "1/2", "concept": c8, "difficulty": 4},
        {"stem": "What is 3/4 - 1/2?", "options": ["2/4", "1/4", "1/2", "2/2"], "correct": "1/4", "concept": c8, "difficulty": 3},
        {"stem": "Calculate: 5/8 - 1/4", "options": ["4/8", "3/8", "4/4", "1/8"], "correct": "3/8", "concept": c8, "difficulty": 4},
        {"stem": "What is 11/12 - 1/3?", "options": ["10/12", "7/12", "8/12", "9/12"], "correct": "7/12", "concept": c8, "difficulty": 5},
        {"stem": "Subtract: 4/5 - 2/10", "options": ["2/5", "3/5", "6/10", "1/5"], "correct": "3/5", "concept": c8, "difficulty": 5},
    ])

    # Variables and Constants Questions (c9) - 8 questions
    questions_data.extend([
        {"stem": "In 3x + 5, what is the constant?", "options": ["3", "x", "5", "3x"], "correct": "5", "concept": c9, "difficulty": 2},
        {"stem": "What is the coefficient of x in 7x - 2?", "options": ["7", "-2", "x", "5"], "correct": "7", "concept": c9, "difficulty": 2},
        {"stem": "Which is a variable in 4y + 9?", "options": ["4", "y", "9", "4y"], "correct": "y", "concept": c9, "difficulty": 2},
        {"stem": "In 2a + 3b, how many variables are there?", "options": ["1", "2", "3", "5"], "correct": "2", "concept": c9, "difficulty": 3},
        {"stem": "What is the constant in 5x?", "options": ["5", "x", "0", "5x"], "correct": "0", "concept": c9, "difficulty": 4},
        {"stem": "Identify the coefficient of n in -4n + 7", "options": ["4", "-4", "7", "n"], "correct": "-4", "concept": c9, "difficulty": 3},
        {"stem": "Which expression has two variables?", "options": ["3x + 2", "5y - y", "2a + 3b", "4z"], "correct": "2a + 3b", "concept": c9, "difficulty": 3},
        {"stem": "What is the coefficient in the term 'x'?", "options": ["0", "1", "x", "None"], "correct": "1", "concept": c9, "difficulty": 4},
    ])

    # Simplifying Expressions Questions (c10) - 8 questions
    questions_data.extend([
        {"stem": "Simplify: 3x + 2x", "options": ["5x", "6x", "5x²", "32x"], "correct": "5x", "concept": c10, "difficulty": 2},
        {"stem": "What is 7y - 3y?", "options": ["4y", "10y", "4", "21y"], "correct": "4y", "concept": c10, "difficulty": 2},
        {"stem": "Simplify: 4a + 2b + 3a", "options": ["7a + 2b", "9ab", "7ab", "4a + 5b"], "correct": "7a + 2b", "concept": c10, "difficulty": 3},
        {"stem": "What is 5x + 3 - 2x?", "options": ["3x + 3", "7x + 3", "3x - 3", "6x"], "correct": "3x + 3", "concept": c10, "difficulty": 3},
        {"stem": "Simplify: 8m - 2m + 4", "options": ["6m + 4", "10m + 4", "6m - 4", "4m + 4"], "correct": "6m + 4", "concept": c10, "difficulty": 3},
        {"stem": "What is 2(x + 3)?", "options": ["2x + 3", "2x + 6", "x + 6", "2x + 5"], "correct": "2x + 6", "concept": c10, "difficulty": 4},
        {"stem": "Simplify: 3(2y - 1)", "options": ["6y - 1", "6y - 3", "5y - 3", "6y + 3"], "correct": "6y - 3", "concept": c10, "difficulty": 4},
        {"stem": "What is 4x + 5 + 2x - 3?", "options": ["6x + 2", "6x + 8", "2x + 2", "6x - 2"], "correct": "6x + 2", "concept": c10, "difficulty": 4},
    ])

    # One-Step Equations Questions (c11) - 10 questions
    questions_data.extend([
        {"stem": "Solve: x + 5 = 12", "options": ["7", "17", "5", "12"], "correct": "7", "concept": c11, "difficulty": 2},
        {"stem": "Solve: y - 3 = 10", "options": ["7", "13", "10", "3"], "correct": "13", "concept": c11, "difficulty": 2},
        {"stem": "Solve: 4x = 20", "options": ["5", "16", "24", "80"], "correct": "5", "concept": c11, "difficulty": 3},
        {"stem": "Solve: n + 8 = 15", "options": ["7", "23", "8", "15"], "correct": "7", "concept": c11, "difficulty": 2},
        {"stem": "Solve: m - 7 = 21", "options": ["14", "28", "21", "7"], "correct": "28", "concept": c11, "difficulty": 3},
        {"stem": "Solve: 6y = 42", "options": ["7", "36", "48", "6"], "correct": "7", "concept": c11, "difficulty": 3},
        {"stem": "Solve: x/3 = 9", "options": ["3", "27", "6", "12"], "correct": "27", "concept": c11, "difficulty": 4},
        {"stem": "Solve: a + 15 = 32", "options": ["17", "47", "15", "32"], "correct": "17", "concept": c11, "difficulty": 3},
        {"stem": "Solve: 5m = 45", "options": ["9", "40", "50", "225"], "correct": "9", "concept": c11, "difficulty": 3},
        {"stem": "Solve: z - 12 = 25", "options": ["13", "37", "25", "12"], "correct": "37", "concept": c11, "difficulty": 3},
    ])

    # Two-Step Equations Questions (c12) - 8 questions
    questions_data.extend([
        {"stem": "Solve: 2x + 3 = 11", "options": ["4", "7", "5.5", "14"], "correct": "4", "concept": c12, "difficulty": 4},
        {"stem": "Solve: 3y - 5 = 10", "options": ["5", "15", "3", "45"], "correct": "5", "concept": c12, "difficulty": 4},
        {"stem": "Solve: 4x + 2 = 18", "options": ["4", "5", "16", "20"], "correct": "4", "concept": c12, "difficulty": 4},
        {"stem": "Solve: 5m - 3 = 22", "options": ["5", "25", "19", "3.8"], "correct": "5", "concept": c12, "difficulty": 5},
        {"stem": "Solve: 2(x + 1) = 10", "options": ["4", "5", "9", "6"], "correct": "4", "concept": c12, "difficulty": 5},
        {"stem": "Solve: 3n + 7 = 25", "options": ["6", "9", "18", "32"], "correct": "6", "concept": c12, "difficulty": 5},
        {"stem": "Solve: 6y - 4 = 20", "options": ["4", "24", "16", "3"], "correct": "4", "concept": c12, "difficulty": 5},
        {"stem": "Solve: (x + 5)/2 = 8", "options": ["11", "3", "16", "6.5"], "correct": "11", "concept": c12, "difficulty": 6},
    ])

    # Add questions to database
    created_count = 0
    for q_data in questions_data:
        existing = db.query(Question).filter(Question.stem == q_data["stem"]).first()
        if existing:
            continue

        question = Question(
            subject_id=subject.id,
            grade_id=grade.id,
            question_type=QuestionType.MULTIPLE_CHOICE,
            difficulty=q_data["difficulty"],
            stem=q_data["stem"],
            options=q_data["options"],
            correct_answer=q_data["correct"],
            solution_explanation=f"The answer is {q_data['correct']}.",
            language="en",
        )
        db.add(question)
        db.flush()

        # Tag to concept
        qc = QuestionConcept(
            question_id=question.id,
            concept_id=q_data["concept"].id,
            is_primary=1,
        )
        db.add(qc)
        created_count += 1

    db.commit()
    print(f"Created {created_count} questions.")


def update_student_profile(db, users, curriculum, grade):
    """Update demo student with curriculum and grade."""
    student_user = users.get(UserRole.STUDENT)
    if student_user:
        profile = db.query(StudentProfile).filter(
            StudentProfile.user_id == student_user.id
        ).first()
        if profile:
            profile.curriculum_id = curriculum.id
            profile.grade_id = grade.id
            profile.onboarding_completed = True
            db.commit()
            print("Updated student profile with curriculum and grade.")


def main():
    """Run seed script."""
    print("Starting seed...")

    create_tables()

    db = SessionLocal()
    try:
        users = seed_users(db)
        curriculum, subject, grade = seed_curriculum(db)
        concepts = seed_strands_and_concepts(db, subject, grade)
        seed_prerequisites(db, concepts)
        seed_lessons(db, concepts)
        seed_questions(db, subject, grade, concepts)
        update_student_profile(db, users, curriculum, grade)

        print("\nSeed completed successfully!")
        print("\nDemo accounts:")
        print("  Admin:   admin@masomo.co.ke / admin123")
        print("  Teacher: teacher@masomo.co.ke / teacher123")
        print("  Student: student@masomo.co.ke / student123")

    finally:
        db.close()


if __name__ == "__main__":
    main()
