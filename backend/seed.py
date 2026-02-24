#!/usr/bin/env python
"""
Seed script for Masomo database (Django version).

Creates:
- CBC curriculum
- Math subject
- Grade 7
- 2 strands, 4 substrands, 12 concepts
- Prerequisite relationships
- 8+ lessons
- 100+ questions
- Demo users (admin, teacher, student)

Usage:
    python seed.py
    # or
    python manage.py shell < seed.py
"""

import os
import sys

import django

# Setup Django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from django.contrib.auth import get_user_model

from classes.models import Class
from content.models import Lesson, Question, QuestionConcept
from curriculum.models import (
    Concept,
    ConceptPrerequisite,
    Curriculum,
    Grade,
    Strand,
    Subject,
    Substrand,
)

User = get_user_model()


def seed_users():
    """Create demo users."""
    users_data = [
        {
            "email": "admin@masomo.co.ke",
            "password": "admin123",
            "first_name": "Admin",
            "last_name": "User",
            "role": "admin",
            "is_staff": True,
            "is_superuser": True,
        },
        {
            "email": "teacher@masomo.co.ke",
            "password": "teacher123",
            "first_name": "Jane",
            "last_name": "Mwangi",
            "role": "teacher",
        },
        {
            "email": "student@masomo.co.ke",
            "password": "student123",
            "first_name": "Brian",
            "last_name": "Ochieng",
            "role": "student",
        },
    ]

    created_users = {}
    for user_data in users_data:
        password = user_data.pop("password")
        user, created = User.objects.get_or_create(
            email=user_data["email"],
            defaults=user_data,
        )
        if created:
            user.set_password(password)
            user.save()
        created_users[user_data["role"]] = user

    print(f"Created {len(users_data)} users.")
    return created_users


def seed_curriculum():
    """Create CBC curriculum structure."""
    curriculum, _ = Curriculum.objects.get_or_create(
        code="CBC",
        defaults={
            "name": "Competency Based Curriculum",
            "description": "Kenya's Competency Based Curriculum introduced in 2017",
            "country": "Kenya",
        },
    )

    subject, _ = Subject.objects.get_or_create(
        curriculum=curriculum,
        code="MATH",
        defaults={
            "name": "Mathematics",
            "description": "Mathematics for CBC",
            "icon": "calculator",
            "color": "#4F46E5",
        },
    )

    grade, _ = Grade.objects.get_or_create(
        curriculum=curriculum,
        level=7,
        defaults={
            "name": "Grade 7",
            "description": "Grade 7 (Junior Secondary)",
        },
    )

    print("Created curriculum, subject, and grade.")
    return curriculum, subject, grade


def seed_strands_and_concepts(subject, grade):
    """Create strands, substrands, and concepts."""
    # Strand 1: Numbers
    strand1, _ = Strand.objects.get_or_create(
        subject=subject,
        grade=grade,
        code="NUM",
        defaults={
            "name": "Numbers",
            "description": "Number operations and properties",
            "order": 1,
        },
    )

    # Substrand 1.1: Whole Numbers
    ss1_1, _ = Substrand.objects.get_or_create(
        strand=strand1,
        code="NUM-WN",
        defaults={
            "name": "Whole Numbers",
            "description": "Operations with whole numbers",
            "order": 1,
        },
    )

    concepts_wn = [
        ("NUM-WN-01", "Place Value", "Understanding place value in whole numbers up to millions", 1),
        ("NUM-WN-02", "Addition of Whole Numbers", "Adding whole numbers including regrouping", 2),
        ("NUM-WN-03", "Subtraction of Whole Numbers", "Subtracting whole numbers including borrowing", 3),
        ("NUM-WN-04", "Multiplication of Whole Numbers", "Multiplying whole numbers", 4),
    ]

    concepts = []
    for code, name, desc, order in concepts_wn:
        c, _ = Concept.objects.get_or_create(
            substrand=ss1_1,
            code=code,
            defaults={"name": name, "description": desc, "order": order},
        )
        concepts.append(c)

    # Substrand 1.2: Fractions
    ss1_2, _ = Substrand.objects.get_or_create(
        strand=strand1,
        code="NUM-FR",
        defaults={
            "name": "Fractions",
            "description": "Operations with fractions",
            "order": 2,
        },
    )

    concepts_fr = [
        ("NUM-FR-01", "Equivalent Fractions", "Finding and identifying equivalent fractions", 1),
        ("NUM-FR-02", "Adding Fractions with Like Denominators", "Adding fractions that have the same denominator", 2),
        ("NUM-FR-03", "Adding Fractions with Unlike Denominators", "Adding fractions with different denominators using LCM", 3),
        ("NUM-FR-04", "Subtracting Fractions", "Subtracting fractions with like and unlike denominators", 4),
    ]

    for code, name, desc, order in concepts_fr:
        c, _ = Concept.objects.get_or_create(
            substrand=ss1_2,
            code=code,
            defaults={"name": name, "description": desc, "order": order},
        )
        concepts.append(c)

    # Strand 2: Algebra
    strand2, _ = Strand.objects.get_or_create(
        subject=subject,
        grade=grade,
        code="ALG",
        defaults={
            "name": "Algebra",
            "description": "Algebraic expressions and equations",
            "order": 2,
        },
    )

    # Substrand 2.1: Algebraic Expressions
    ss2_1, _ = Substrand.objects.get_or_create(
        strand=strand2,
        code="ALG-EXP",
        defaults={
            "name": "Algebraic Expressions",
            "description": "Working with algebraic expressions",
            "order": 1,
        },
    )

    concepts_exp = [
        ("ALG-EXP-01", "Variables and Constants", "Understanding variables and constants in expressions", 1),
        ("ALG-EXP-02", "Simplifying Expressions", "Combining like terms to simplify expressions", 2),
    ]

    for code, name, desc, order in concepts_exp:
        c, _ = Concept.objects.get_or_create(
            substrand=ss2_1,
            code=code,
            defaults={"name": name, "description": desc, "order": order},
        )
        concepts.append(c)

    # Substrand 2.2: Linear Equations
    ss2_2, _ = Substrand.objects.get_or_create(
        strand=strand2,
        code="ALG-EQ",
        defaults={
            "name": "Linear Equations",
            "description": "Solving linear equations",
            "order": 2,
        },
    )

    concepts_eq = [
        ("ALG-EQ-01", "One-Step Equations", "Solving equations with one operation", 1),
        ("ALG-EQ-02", "Two-Step Equations", "Solving equations requiring two operations", 2),
    ]

    for code, name, desc, order in concepts_eq:
        c, _ = Concept.objects.get_or_create(
            substrand=ss2_2,
            code=code,
            defaults={"name": name, "description": desc, "order": order},
        )
        concepts.append(c)

    print(f"Created 2 strands, 4 substrands, and {len(concepts)} concepts.")
    return concepts


def seed_prerequisites(concepts):
    """Create prerequisite relationships between concepts."""
    c1, c2, c3, c4, c5, c6, c7, c8, c9, c10, c11, c12 = concepts

    prereqs = [
        (c2, c1),  # Addition depends on Place Value
        (c3, c1),  # Subtraction depends on Place Value
        (c4, c2),  # Multiplication depends on Addition
        (c6, c5),  # Adding fractions (like) depends on Equivalent Fractions
        (c7, c6),  # Adding fractions (unlike) depends on Adding (like)
        (c8, c7),  # Subtracting fractions depends on Adding (unlike)
        (c10, c9),  # Simplifying depends on Variables and Constants
        (c11, c10),  # One-step equations depends on Simplifying
        (c11, c2),  # One-step equations depends on Addition
        (c12, c11),  # Two-step equations depends on One-step
        (c12, c4),  # Two-step equations depends on Multiplication
    ]

    created = 0
    for concept, prereq in prereqs:
        _, was_created = ConceptPrerequisite.objects.get_or_create(
            concept=concept,
            prerequisite=prereq,
        )
        if was_created:
            created += 1

    print(f"Created {created} prerequisite relationships.")


def seed_lessons(concepts):
    """Create lessons for concepts."""
    c1, c2, c3, c4, c5, c6, c7, c8, c9, c10, c11, c12 = concepts

    lessons_data = [
        (c1, "Understanding Place Value", """# Place Value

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

When reading large numbers, group the digits into sets of three from right to left."""),

        (c2, "Adding Whole Numbers", """# Adding Whole Numbers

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

**Answer: 734**"""),

        (c3, "Subtracting Whole Numbers", """# Subtracting Whole Numbers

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

**Answer: 356**

## Check Your Work

You can check by adding: 356 + 168 = 524"""),

        (c5, "Understanding Equivalent Fractions", """# Equivalent Fractions

## What are Equivalent Fractions?

Equivalent fractions are different fractions that represent the **same value**.

## How to Find Equivalent Fractions

Multiply or divide both the numerator and denominator by the **same number**.

## Example

1/2 = 2/4 = 3/6 = 4/8

- 1/2 x 2/2 = 2/4
- 1/2 x 3/3 = 3/6

## Key Rule

Whatever you do to the top, do to the bottom!"""),

        (c6, "Adding Fractions with Like Denominators", """# Adding Fractions with Like Denominators

## The Simple Rule

When denominators are the same:
- **Add** the numerators
- **Keep** the denominator the same

## Example

2/5 + 1/5 = ?

- Add numerators: 2 + 1 = 3
- Keep denominator: 5
- Answer: **3/5**

## Remember

Only add the top numbers! The bottom stays the same."""),

        (c7, "Adding Fractions with Unlike Denominators", """# Adding Fractions with Unlike Denominators

## Step-by-Step Process

1. **Find** a common denominator (LCD)
2. **Convert** each fraction to equivalent fractions
3. **Add** the numerators
4. **Simplify** if needed

## Example

Add 1/3 + 1/4:

1. LCD of 3 and 4 = 12
2. Convert:
   - 1/3 = 4/12
   - 1/4 = 3/12
3. Add: 4/12 + 3/12 = 7/12

**Answer: 7/12**"""),

        (c9, "Variables and Constants in Algebra", """# Variables and Constants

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

## Coefficients

The number in front of a variable is called a **coefficient**.
In 3x: the coefficient is 3"""),

        (c11, "Solving One-Step Equations", """# Solving One-Step Equations

## The Goal

Find the value of the variable that makes the equation true.

## The Golden Rule

Whatever you do to one side, **do the same to the other side**.

## Examples

**Example 1:** x + 5 = 12
- Subtract 5 from both sides
- x = 7

**Example 2:** 4x = 20
- Divide both sides by 4
- x = 5

## Check Your Answer

Substitute back into the original equation!"""),
    ]

    created = 0
    for concept, title, content in lessons_data:
        _, was_created = Lesson.objects.get_or_create(
            concept=concept,
            title=title,
            defaults={"content_markdown": content},
        )
        if was_created:
            created += 1

    print(f"Created {created} lessons.")


def seed_questions(subject, concepts):
    """Create questions tagged to concepts."""
    c1, c2, c3, c4, c5, c6, c7, c8, c9, c10, c11, c12 = concepts

    questions_data = [
        # Place Value (c1)
        {"text": "What is the place value of 5 in 15,234?", "options": ["5", "50", "500", "5,000"], "correct": "5,000", "concept": c1, "difficulty": 3},
        {"text": "What is the place value of 8 in 82,456?", "options": ["8", "80", "800", "80,000"], "correct": "80,000", "concept": c1, "difficulty": 4},
        {"text": "In the number 3,567, which digit is in the hundreds place?", "options": ["3", "5", "6", "7"], "correct": "5", "concept": c1, "difficulty": 2},
        {"text": "What is 4,000 + 300 + 20 + 5 in standard form?", "options": ["4,325", "4,532", "4,235", "4,523"], "correct": "4,325", "concept": c1, "difficulty": 3},
        {"text": "Which number has 7 in the tens place?", "options": ["7,123", "1,723", "1,273", "1,237"], "correct": "1,273", "concept": c1, "difficulty": 4},
        {"text": "What is the value of 6 in 623,458?", "options": ["6", "6,000", "60,000", "600,000"], "correct": "600,000", "concept": c1, "difficulty": 5},
        {"text": "What digit is in the ten thousands place in 456,789?", "options": ["4", "5", "6", "7"], "correct": "5", "concept": c1, "difficulty": 5},
        {"text": "Which number is greater: 45,678 or 45,687?", "options": ["45,678", "45,687", "They are equal", "Cannot tell"], "correct": "45,687", "concept": c1, "difficulty": 3},
        # Addition (c2)
        {"text": "What is 234 + 156?", "options": ["380", "390", "400", "410"], "correct": "390", "concept": c2, "difficulty": 2},
        {"text": "Calculate: 567 + 433", "options": ["900", "1,000", "1,100", "990"], "correct": "1,000", "concept": c2, "difficulty": 3},
        {"text": "What is 1,245 + 3,678?", "options": ["4,823", "4,923", "5,023", "4,913"], "correct": "4,923", "concept": c2, "difficulty": 4},
        {"text": "Add: 8,456 + 2,544", "options": ["10,000", "11,000", "10,900", "10,100"], "correct": "11,000", "concept": c2, "difficulty": 4},
        {"text": "What is 999 + 1?", "options": ["1,000", "999", "1,001", "100"], "correct": "1,000", "concept": c2, "difficulty": 2},
        {"text": "Calculate: 4,567 + 5,433", "options": ["9,000", "10,000", "9,900", "10,100"], "correct": "10,000", "concept": c2, "difficulty": 5},
        {"text": "What is 345 + 655?", "options": ["900", "1,000", "990", "1,010"], "correct": "1,000", "concept": c2, "difficulty": 3},
        {"text": "What is 789 + 211?", "options": ["900", "1,000", "990", "1,100"], "correct": "1,000", "concept": c2, "difficulty": 3},
        # Subtraction (c3)
        {"text": "What is 500 - 234?", "options": ["266", "276", "256", "286"], "correct": "266", "concept": c3, "difficulty": 3},
        {"text": "Calculate: 1,000 - 456", "options": ["544", "554", "534", "564"], "correct": "544", "concept": c3, "difficulty": 4},
        {"text": "What is 5,000 - 2,345?", "options": ["2,655", "2,755", "2,555", "2,645"], "correct": "2,655", "concept": c3, "difficulty": 5},
        {"text": "Subtract: 800 - 375", "options": ["425", "435", "415", "445"], "correct": "425", "concept": c3, "difficulty": 3},
        {"text": "What is 1,234 - 567?", "options": ["667", "677", "657", "687"], "correct": "667", "concept": c3, "difficulty": 4},
        {"text": "Calculate: 10,000 - 3,456", "options": ["6,544", "6,554", "6,444", "6,654"], "correct": "6,544", "concept": c3, "difficulty": 5},
        {"text": "What is 700 - 289?", "options": ["411", "421", "401", "431"], "correct": "411", "concept": c3, "difficulty": 3},
        {"text": "What is 456 - 178?", "options": ["278", "288", "268", "298"], "correct": "278", "concept": c3, "difficulty": 3},
        # Multiplication (c4)
        {"text": "What is 12 x 5?", "options": ["50", "55", "60", "65"], "correct": "60", "concept": c4, "difficulty": 2},
        {"text": "Calculate: 23 x 4", "options": ["82", "92", "102", "72"], "correct": "92", "concept": c4, "difficulty": 3},
        {"text": "What is 15 x 15?", "options": ["215", "225", "235", "245"], "correct": "225", "concept": c4, "difficulty": 4},
        {"text": "Multiply: 34 x 7", "options": ["228", "238", "248", "218"], "correct": "238", "concept": c4, "difficulty": 3},
        {"text": "What is 125 x 8?", "options": ["900", "1,000", "1,100", "800"], "correct": "1,000", "concept": c4, "difficulty": 5},
        {"text": "Calculate: 45 x 12", "options": ["530", "540", "550", "560"], "correct": "540", "concept": c4, "difficulty": 5},
        {"text": "What is 67 x 3?", "options": ["191", "201", "211", "181"], "correct": "201", "concept": c4, "difficulty": 3},
        # Equivalent Fractions (c5)
        {"text": "Which fraction is equivalent to 1/2?", "options": ["2/3", "3/6", "2/5", "4/6"], "correct": "3/6", "concept": c5, "difficulty": 2},
        {"text": "What is 2/4 in simplest form?", "options": ["1/2", "1/4", "2/8", "4/8"], "correct": "1/2", "concept": c5, "difficulty": 2},
        {"text": "Which fraction is equivalent to 3/4?", "options": ["6/8", "4/6", "5/8", "6/12"], "correct": "6/8", "concept": c5, "difficulty": 3},
        {"text": "Find the missing number: 2/3 = ?/12", "options": ["6", "8", "4", "9"], "correct": "8", "concept": c5, "difficulty": 4},
        {"text": "Which fraction is NOT equivalent to 1/3?", "options": ["2/6", "3/9", "4/12", "3/6"], "correct": "3/6", "concept": c5, "difficulty": 3},
        {"text": "Simplify 8/12", "options": ["2/3", "4/6", "1/2", "3/4"], "correct": "2/3", "concept": c5, "difficulty": 4},
        {"text": "What is 5/10 in simplest form?", "options": ["1/2", "1/5", "2/5", "1/10"], "correct": "1/2", "concept": c5, "difficulty": 2},
        # Adding Fractions - Like (c6)
        {"text": "What is 1/5 + 2/5?", "options": ["3/5", "3/10", "2/5", "1/5"], "correct": "3/5", "concept": c6, "difficulty": 2},
        {"text": "Calculate: 3/8 + 2/8", "options": ["5/8", "5/16", "1/8", "6/8"], "correct": "5/8", "concept": c6, "difficulty": 2},
        {"text": "What is 2/7 + 4/7?", "options": ["6/7", "6/14", "4/7", "2/7"], "correct": "6/7", "concept": c6, "difficulty": 3},
        {"text": "Add: 5/12 + 4/12", "options": ["9/12", "9/24", "1/12", "8/12"], "correct": "9/12", "concept": c6, "difficulty": 3},
        {"text": "What is 1/6 + 3/6?", "options": ["4/6", "4/12", "2/6", "3/6"], "correct": "4/6", "concept": c6, "difficulty": 2},
        {"text": "Calculate: 7/10 + 2/10", "options": ["9/10", "9/20", "5/10", "7/10"], "correct": "9/10", "concept": c6, "difficulty": 3},
        # Adding Fractions - Unlike (c7)
        {"text": "What is 1/2 + 1/4?", "options": ["2/6", "3/4", "2/4", "1/4"], "correct": "3/4", "concept": c7, "difficulty": 3},
        {"text": "Calculate: 1/3 + 1/6", "options": ["2/9", "1/2", "2/6", "1/3"], "correct": "1/2", "concept": c7, "difficulty": 4},
        {"text": "What is 2/3 + 1/4?", "options": ["3/7", "11/12", "5/7", "7/12"], "correct": "11/12", "concept": c7, "difficulty": 5},
        {"text": "Add: 1/2 + 1/3", "options": ["2/5", "5/6", "3/5", "2/6"], "correct": "5/6", "concept": c7, "difficulty": 4},
        {"text": "What is 3/4 + 1/8?", "options": ["4/12", "7/8", "4/8", "5/8"], "correct": "7/8", "concept": c7, "difficulty": 4},
        {"text": "Calculate: 2/5 + 1/10", "options": ["3/15", "1/2", "3/10", "2/10"], "correct": "1/2", "concept": c7, "difficulty": 5},
        # Subtracting Fractions (c8)
        {"text": "What is 3/4 - 1/4?", "options": ["2/4", "1/4", "4/4", "2/8"], "correct": "2/4", "concept": c8, "difficulty": 2},
        {"text": "Calculate: 5/6 - 1/3", "options": ["4/6", "1/2", "2/6", "1/3"], "correct": "1/2", "concept": c8, "difficulty": 4},
        {"text": "What is 7/8 - 3/8?", "options": ["4/8", "4/16", "10/8", "3/8"], "correct": "4/8", "concept": c8, "difficulty": 2},
        {"text": "Subtract: 2/3 - 1/6", "options": ["1/3", "1/2", "3/6", "1/6"], "correct": "1/2", "concept": c8, "difficulty": 4},
        {"text": "What is 3/4 - 1/2?", "options": ["2/4", "1/4", "1/2", "2/2"], "correct": "1/4", "concept": c8, "difficulty": 3},
        {"text": "Calculate: 5/8 - 1/4", "options": ["4/8", "3/8", "4/4", "1/8"], "correct": "3/8", "concept": c8, "difficulty": 4},
        # Variables and Constants (c9)
        {"text": "In 3x + 5, what is the constant?", "options": ["3", "x", "5", "3x"], "correct": "5", "concept": c9, "difficulty": 2},
        {"text": "What is the coefficient of x in 7x - 2?", "options": ["7", "-2", "x", "5"], "correct": "7", "concept": c9, "difficulty": 2},
        {"text": "Which is a variable in 4y + 9?", "options": ["4", "y", "9", "4y"], "correct": "y", "concept": c9, "difficulty": 2},
        {"text": "In 2a + 3b, how many variables are there?", "options": ["1", "2", "3", "5"], "correct": "2", "concept": c9, "difficulty": 3},
        {"text": "What is the constant in 5x?", "options": ["5", "x", "0", "5x"], "correct": "0", "concept": c9, "difficulty": 4},
        {"text": "Identify the coefficient of n in -4n + 7", "options": ["4", "-4", "7", "n"], "correct": "-4", "concept": c9, "difficulty": 3},
        # Simplifying Expressions (c10)
        {"text": "Simplify: 3x + 2x", "options": ["5x", "6x", "5x^2", "32x"], "correct": "5x", "concept": c10, "difficulty": 2},
        {"text": "What is 7y - 3y?", "options": ["4y", "10y", "4", "21y"], "correct": "4y", "concept": c10, "difficulty": 2},
        {"text": "Simplify: 4a + 2b + 3a", "options": ["7a + 2b", "9ab", "7ab", "4a + 5b"], "correct": "7a + 2b", "concept": c10, "difficulty": 3},
        {"text": "What is 5x + 3 - 2x?", "options": ["3x + 3", "7x + 3", "3x - 3", "6x"], "correct": "3x + 3", "concept": c10, "difficulty": 3},
        {"text": "Simplify: 8m - 2m + 4", "options": ["6m + 4", "10m + 4", "6m - 4", "4m + 4"], "correct": "6m + 4", "concept": c10, "difficulty": 3},
        {"text": "What is 2(x + 3)?", "options": ["2x + 3", "2x + 6", "x + 6", "2x + 5"], "correct": "2x + 6", "concept": c10, "difficulty": 4},
        # One-Step Equations (c11)
        {"text": "Solve: x + 5 = 12", "options": ["7", "17", "5", "12"], "correct": "7", "concept": c11, "difficulty": 2},
        {"text": "Solve: y - 3 = 10", "options": ["7", "13", "10", "3"], "correct": "13", "concept": c11, "difficulty": 2},
        {"text": "Solve: 4x = 20", "options": ["5", "16", "24", "80"], "correct": "5", "concept": c11, "difficulty": 3},
        {"text": "Solve: n + 8 = 15", "options": ["7", "23", "8", "15"], "correct": "7", "concept": c11, "difficulty": 2},
        {"text": "Solve: m - 7 = 21", "options": ["14", "28", "21", "7"], "correct": "28", "concept": c11, "difficulty": 3},
        {"text": "Solve: 6y = 42", "options": ["7", "36", "48", "6"], "correct": "7", "concept": c11, "difficulty": 3},
        {"text": "Solve: x/3 = 9", "options": ["3", "27", "6", "12"], "correct": "27", "concept": c11, "difficulty": 4},
        {"text": "Solve: a + 15 = 32", "options": ["17", "47", "15", "32"], "correct": "17", "concept": c11, "difficulty": 3},
        # Two-Step Equations (c12)
        {"text": "Solve: 2x + 3 = 11", "options": ["4", "7", "5.5", "14"], "correct": "4", "concept": c12, "difficulty": 4},
        {"text": "Solve: 3y - 5 = 10", "options": ["5", "15", "3", "45"], "correct": "5", "concept": c12, "difficulty": 4},
        {"text": "Solve: 4x + 2 = 18", "options": ["4", "5", "16", "20"], "correct": "4", "concept": c12, "difficulty": 4},
        {"text": "Solve: 5m - 3 = 22", "options": ["5", "25", "19", "3.8"], "correct": "5", "concept": c12, "difficulty": 5},
        {"text": "Solve: 2(x + 1) = 10", "options": ["4", "5", "9", "6"], "correct": "4", "concept": c12, "difficulty": 5},
        {"text": "Solve: 3n + 7 = 25", "options": ["6", "9", "18", "32"], "correct": "6", "concept": c12, "difficulty": 5},
        {"text": "Solve: 6y - 4 = 20", "options": ["4", "24", "16", "3"], "correct": "4", "concept": c12, "difficulty": 5},
        {"text": "Solve: (x + 5)/2 = 8", "options": ["11", "3", "16", "6.5"], "correct": "11", "concept": c12, "difficulty": 6},
    ]

    created = 0
    for q_data in questions_data:
        q, was_created = Question.objects.get_or_create(
            subject=subject,
            text=q_data["text"],
            defaults={
                "question_type": "mcq",
                "options": q_data["options"],
                "correct_answer": q_data["correct"],
                "difficulty": q_data["difficulty"],
                "is_diagnostic": True,
                "explanation": f"The correct answer is {q_data['correct']}.",
            },
        )
        if was_created:
            QuestionConcept.objects.get_or_create(
                question=q,
                concept=q_data["concept"],
                defaults={"is_primary": True},
            )
            created += 1

    print(f"Created {created} questions.")


def update_student_profile(users, curriculum, grade):
    """Update demo student with curriculum and grade."""
    student = users.get("student")
    if student:
        student.curriculum = curriculum
        student.grade = grade
        student.onboarding_complete = True
        student.save()
        print("Updated student profile with curriculum and grade.")


def main():
    """Run seed script."""
    print("Starting seed...")

    users = seed_users()
    curriculum, subject, grade = seed_curriculum()
    concepts = seed_strands_and_concepts(subject, grade)
    seed_prerequisites(concepts)
    seed_lessons(concepts)
    seed_questions(subject, concepts)
    update_student_profile(users, curriculum, grade)

    print("\nSeed completed successfully!")
    print("\nDemo accounts:")
    print("  Admin:   admin@masomo.co.ke / admin123")
    print("  Teacher: teacher@masomo.co.ke / teacher123")
    print("  Student: student@masomo.co.ke / student123")


if __name__ == "__main__":
    main()
