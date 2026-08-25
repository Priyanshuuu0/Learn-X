"""
Seed script to populate the LEARN-X database with realistic sample data.

Includes:
- Mathematics concepts & prerequisite graph
- 30 metadata-rich questions across Numbers, Fractions, Ratio, Percentage, Profit & Loss
- Demo users (Rahul, Priya, Aman, Sneha, Arjun, Dr. Sharma)
- Pre-populated assessment histories for class analytics
"""

import sys
import os
from datetime import datetime, timezone, timedelta

# Ensure app module is in path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import engine, SessionLocal, create_tables, Base
from app.models.user import User, Student, Teacher
from app.models.concept import Concept, ConceptPrerequisite
from app.models.question import Question
from app.models.assessment import Assessment, Answer
from app.models.diagnosis import Diagnosis, Intervention, Retest, RetestAnswer
from app.services.auth_service import hash_password
from app.ai.engine import diagnosis_engine


def seed_database():
    print("Creating database tables...")
    create_tables()

    db = SessionLocal()
    try:
        # Check if already seeded
        if db.query(User).filter(User.email == "rahul@demo.com").first():
            print("Database already seeded!")
            return

        print("Seeding Concepts...")
        c_numbers = Concept(
            name="Numbers",
            description="Number systems, place value, operations, and basic arithmetic properties.",
            difficulty_order=1,
        )
        c_fractions = Concept(
            name="Fractions",
            description="Numerator, denominator, equivalent fractions, operations, and fractional parts of quantities.",
            difficulty_order=2,
        )
        c_ratio = Concept(
            name="Ratio",
            description="Comparing quantities, ratios, proportions, and dividing quantities in given ratios.",
            difficulty_order=3,
        )
        c_percentage = Concept(
            name="Percentage",
            description="Fractions of 100, percentage calculations, increases/decreases, and conversions.",
            difficulty_order=4,
        )
        c_profit_loss = Concept(
            name="Profit & Loss",
            description="Cost price, selling price, profit/loss percentage, markups, and discounts.",
            difficulty_order=5,
        )

        db.add_all([c_numbers, c_fractions, c_ratio, c_percentage, c_profit_loss])
        db.commit()

        # Refresh concepts to get IDs
        concepts = {c.name: c for c in [c_numbers, c_fractions, c_ratio, c_percentage, c_profit_loss]}

        print("Seeding Concept Prerequisites...")
        prereqs = [
            # Fractions depends on Numbers
            ConceptPrerequisite(concept_id=concepts["Fractions"].id, prerequisite_id=concepts["Numbers"].id),
            # Ratio depends on Fractions
            ConceptPrerequisite(concept_id=concepts["Ratio"].id, prerequisite_id=concepts["Fractions"].id),
            # Percentage depends on Ratio & Fractions
            ConceptPrerequisite(concept_id=concepts["Percentage"].id, prerequisite_id=concepts["Ratio"].id),
            ConceptPrerequisite(concept_id=concepts["Percentage"].id, prerequisite_id=concepts["Fractions"].id),
            # Profit & Loss depends on Percentage & Fractions
            ConceptPrerequisite(concept_id=concepts["Profit & Loss"].id, prerequisite_id=concepts["Percentage"].id),
            ConceptPrerequisite(concept_id=concepts["Profit & Loss"].id, prerequisite_id=concepts["Fractions"].id),
        ]
        db.add_all(prereqs)
        db.commit()

        print("Seeding Questions...")
        questions_data = [
            # NUMBERS (5 questions)
            {
                "question_text": "What is the value of 15 + 6 × (12 - 4) ÷ 2?",
                "option_a": "39",
                "option_b": "84",
                "option_c": "34",
                "option_d": "51",
                "correct_answer": "a",
                "concept_id": concepts["Numbers"].id,
                "prerequisite_concept_id": None,
                "difficulty": "easy",
                "mistake_type": "computational",
                "explanation": "Follow BODMAS: Parentheses first (12-4)=8. Then 6×8=48. Then 48÷2=24. Finally 15+24=39.",
            },
            {
                "question_text": "Which of the following is a prime number?",
                "option_a": "51",
                "option_b": "57",
                "option_c": "61",
                "option_d": "87",
                "correct_answer": "c",
                "concept_id": concepts["Numbers"].id,
                "prerequisite_concept_id": None,
                "difficulty": "easy",
                "mistake_type": "conceptual",
                "explanation": "51 = 3×17, 57 = 3×19, 87 = 3×29. 61 is only divisible by 1 and itself.",
            },
            {
                "question_text": "What is the Greatest Common Divisor (GCD) of 36 and 48?",
                "option_a": "6",
                "option_b": "12",
                "option_c": "18",
                "option_d": "24",
                "correct_answer": "b",
                "concept_id": concepts["Numbers"].id,
                "prerequisite_concept_id": None,
                "difficulty": "medium",
                "mistake_type": "conceptual",
                "explanation": "Factors of 36: 1,2,3,4,6,9,12,18,36. Factors of 48: 1,2,3,4,6,8,12,16,24,48. The largest common factor is 12.",
            },
            {
                "question_text": "Find the Least Common Multiple (LCM) of 12, 15, and 20.",
                "option_a": "60",
                "option_b": "120",
                "option_c": "180",
                "option_d": "300",
                "correct_answer": "a",
                "concept_id": concepts["Numbers"].id,
                "prerequisite_concept_id": None,
                "difficulty": "medium",
                "mistake_type": "computational",
                "explanation": "12=2²×3, 15=3×5, 20=2²×5. LCM = 2²×3×5 = 60.",
            },
            {
                "question_text": "If a number x is divided by 7, the remainder is 4. What is the remainder when (3x + 2) is divided by 7?",
                "option_a": "0",
                "option_b": "2",
                "option_c": "4",
                "option_d": "6",
                "correct_answer": "a",
                "concept_id": concepts["Numbers"].id,
                "prerequisite_concept_id": None,
                "difficulty": "hard",
                "mistake_type": "application",
                "explanation": "x ≡ 4 (mod 7). So 3x+2 ≡ 3(4)+2 = 14 ≡ 0 (mod 7). The remainder is 0.",
            },

            # FRACTIONS (6 questions)
            {
                "question_text": "What is 3/4 + 2/5?",
                "option_a": "5/9",
                "option_b": "23/20",
                "option_c": "11/20",
                "option_d": "6/20",
                "correct_answer": "b",
                "concept_id": concepts["Fractions"].id,
                "prerequisite_concept_id": concepts["Numbers"].id,
                "difficulty": "easy",
                "mistake_type": "conceptual",
                "explanation": "LCM of 4 and 5 is 20. Convert: 15/20 + 8/20 = 23/20.",
            },
            {
                "question_text": "Which of the following fractions is equivalent to 18/24 in its simplest form?",
                "option_a": "2/3",
                "option_b": "3/4",
                "option_c": "4/5",
                "option_d": "9/12",
                "correct_answer": "b",
                "concept_id": concepts["Fractions"].id,
                "prerequisite_concept_id": concepts["Numbers"].id,
                "difficulty": "easy",
                "mistake_type": "computational",
                "explanation": "Divide numerator and denominator by GCD(18, 24) = 6: 18÷6 = 3, 24÷6 = 4 → 3/4.",
            },
            {
                "question_text": "Calculate: (5/6) ÷ (2/3).",
                "option_a": "5/9",
                "option_b": "5/4",
                "option_c": "10/18",
                "option_d": "7/9",
                "correct_answer": "b",
                "concept_id": concepts["Fractions"].id,
                "prerequisite_concept_id": concepts["Numbers"].id,
                "difficulty": "medium",
                "mistake_type": "conceptual",
                "explanation": "Multiply by reciprocal: (5/6) × (3/2) = 15/12 = 5/4.",
            },
            {
                "question_text": "Evaluate: 2 1/3 - 1 3/4.",
                "option_a": "7/12",
                "option_b": "5/12",
                "option_c": "1 1/12",
                "option_d": "2/3",
                "correct_answer": "a",
                "concept_id": concepts["Fractions"].id,
                "prerequisite_concept_id": concepts["Numbers"].id,
                "difficulty": "medium",
                "mistake_type": "computational",
                "explanation": "Convert to improper fractions: 7/3 - 7/4 = 28/12 - 21/12 = 7/12.",
            },
            {
                "question_text": "A vessel contains 350 liters of milk and water. If 3/7 of the liquid is milk, how many liters of water are in the vessel?",
                "option_a": "150 L",
                "option_b": "200 L",
                "option_c": "120 L",
                "option_d": "210 L",
                "correct_answer": "b",
                "concept_id": concepts["Fractions"].id,
                "prerequisite_concept_id": concepts["Numbers"].id,
                "difficulty": "hard",
                "mistake_type": "application",
                "explanation": "Fraction of water = 1 - 3/7 = 4/7. Water volume = 350 × (4/7) = 200 liters.",
            },
            {
                "question_text": "Convert the fraction 7/8 into a decimal.",
                "option_a": "0.875",
                "option_b": "0.78",
                "option_c": "0.85",
                "option_d": "0.75",
                "correct_answer": "a",
                "concept_id": concepts["Fractions"].id,
                "prerequisite_concept_id": concepts["Numbers"].id,
                "difficulty": "easy",
                "mistake_type": "computational",
                "explanation": "7 ÷ 8 = 0.875.",
            },

            # RATIO (6 questions)
            {
                "question_text": "Simplify the ratio 45 : 75 to its simplest terms.",
                "option_a": "5 : 7",
                "option_b": "3 : 5",
                "option_c": "9 : 15",
                "option_d": "4 : 5",
                "correct_answer": "b",
                "concept_id": concepts["Ratio"].id,
                "prerequisite_concept_id": concepts["Fractions"].id,
                "difficulty": "easy",
                "mistake_type": "conceptual",
                "explanation": "Divide both numbers by GCD(45, 75) = 15: 45/15 = 3, 75/15 = 5 → 3 : 5.",
            },
            {
                "question_text": "If A : B = 2 : 3 and B : C = 4 : 5, find A : B : C.",
                "option_a": "8 : 12 : 15",
                "option_b": "2 : 4 : 5",
                "option_c": "6 : 8 : 10",
                "option_d": "8 : 10 : 15",
                "correct_answer": "a",
                "concept_id": concepts["Ratio"].id,
                "prerequisite_concept_id": concepts["Fractions"].id,
                "difficulty": "medium",
                "mistake_type": "conceptual",
                "explanation": "Make B common: A:B = 8:12 and B:C = 12:15. So A:B:C = 8 : 12 : 15.",
            },
            {
                "question_text": "Divide ₹1,200 between Rahul and Sneha in the ratio 3 : 5. How much does Sneha receive?",
                "option_a": "₹450",
                "option_b": "₹750",
                "option_c": "₹600",
                "option_d": "₹800",
                "correct_answer": "b",
                "concept_id": concepts["Ratio"].id,
                "prerequisite_concept_id": concepts["Fractions"].id,
                "difficulty": "medium",
                "mistake_type": "application",
                "explanation": "Total parts = 3 + 5 = 8. Sneha's share = 5/8 of ₹1200 = 5 × 150 = ₹750.",
            },
            {
                "question_text": "In a class, the ratio of boys to girls is 4 : 5. If there are 36 boys, how many total students are in the class?",
                "option_a": "45",
                "option_b": "81",
                "option_c": "72",
                "option_d": "90",
                "correct_answer": "b",
                "concept_id": concepts["Ratio"].id,
                "prerequisite_concept_id": concepts["Fractions"].id,
                "difficulty": "medium",
                "mistake_type": "application",
                "explanation": "4 parts = 36 boys → 1 part = 9. Total parts = 4 + 5 = 9. Total students = 9 × 9 = 81.",
            },
            {
                "question_text": "If 12 men can complete a project in 20 days, how many days will 15 men take to complete the same project?",
                "option_a": "16 days",
                "option_b": "25 days",
                "option_c": "18 days",
                "option_d": "14 days",
                "correct_answer": "a",
                "concept_id": concepts["Ratio"].id,
                "prerequisite_concept_id": concepts["Fractions"].id,
                "difficulty": "hard",
                "mistake_type": "conceptual",
                "explanation": "Inverse proportion: 12 × 20 = 15 × Days → Days = 240 / 15 = 16 days.",
            },
            {
                "question_text": "Two numbers are in the ratio 7 : 11. If 6 is added to both, the ratio becomes 3 : 4. Find the smaller number.",
                "option_a": "14",
                "option_b": "21",
                "option_c": "28",
                "option_d": "35",
                "correct_answer": "a",
                "concept_id": concepts["Ratio"].id,
                "prerequisite_concept_id": concepts["Fractions"].id,
                "difficulty": "hard",
                "mistake_type": "application",
                "explanation": "(7x + 6)/(11x + 6) = 3/4 → 4(7x+6) = 3(11x+6) → 28x+24 = 33x+18 → 5x = 6 → x = 2. Smaller number = 7x = 14.",
            },

            # PERCENTAGE (6 questions)
            {
                "question_text": "Express the fraction 3/8 as a percentage.",
                "option_a": "37.5%",
                "option_b": "35%",
                "option_c": "38%",
                "option_d": "42.5%",
                "correct_answer": "a",
                "concept_id": concepts["Percentage"].id,
                "prerequisite_concept_id": concepts["Fractions"].id,
                "difficulty": "easy",
                "mistake_type": "conceptual",
                "explanation": "(3/8) × 100 = 300 / 8 = 37.5%.",
            },
            {
                "question_text": "What is 45% of 600?",
                "option_a": "240",
                "option_b": "270",
                "option_c": "300",
                "option_d": "225",
                "correct_answer": "b",
                "concept_id": concepts["Percentage"].id,
                "prerequisite_concept_id": concepts["Fractions"].id,
                "difficulty": "easy",
                "mistake_type": "computational",
                "explanation": "(45/100) × 600 = 45 × 6 = 270.",
            },
            {
                "question_text": "If a student scores 420 out of 600 marks, what is their percentage score?",
                "option_a": "65%",
                "option_b": "70%",
                "option_c": "75%",
                "option_d": "72%",
                "correct_answer": "b",
                "concept_id": concepts["Percentage"].id,
                "prerequisite_concept_id": concepts["Fractions"].id,
                "difficulty": "medium",
                "mistake_type": "conceptual",
                "explanation": "(420 / 600) × 100 = 420 / 6 = 70%.",
            },
            {
                "question_text": "The price of a laptop increases by 15% from ₹40,000. What is the new price?",
                "option_a": "₹44,000",
                "option_b": "₹46,000",
                "option_c": "₹45,000",
                "option_d": "₹48,000",
                "correct_answer": "b",
                "concept_id": concepts["Percentage"].id,
                "prerequisite_concept_id": concepts["Ratio"].id,
                "difficulty": "medium",
                "mistake_type": "application",
                "explanation": "Increase = 15% of 40,000 = 6,000. New price = 40,000 + 6,000 = ₹46,000.",
            },
            {
                "question_text": "A population decreases from 50,000 to 42,000. What is the percentage decrease?",
                "option_a": "16%",
                "option_b": "14%",
                "option_c": "18%",
                "option_d": "15%",
                "correct_answer": "a",
                "concept_id": concepts["Percentage"].id,
                "prerequisite_concept_id": concepts["Fractions"].id,
                "difficulty": "medium",
                "mistake_type": "application",
                "explanation": "Decrease = 8,000. % decrease = (8,000 / 50,000) × 100 = 16%.",
            },
            {
                "question_text": "If 25% of a number is 120, what is 60% of that same number?",
                "option_a": "240",
                "option_b": "288",
                "option_c": "320",
                "option_d": "360",
                "correct_answer": "b",
                "concept_id": concepts["Percentage"].id,
                "prerequisite_concept_id": concepts["Ratio"].id,
                "difficulty": "hard",
                "mistake_type": "application",
                "explanation": "Number = 120 / 0.25 = 480. 60% of 480 = 0.6 × 480 = 288.",
            },

            # PROFIT & LOSS (7 questions)
            {
                "question_text": "A article bought for ₹500 is sold for ₹625. What is the profit percentage?",
                "option_a": "20%",
                "option_b": "25%",
                "option_c": "30%",
                "option_d": "15%",
                "correct_answer": "b",
                "concept_id": concepts["Profit & Loss"].id,
                "prerequisite_concept_id": concepts["Percentage"].id,
                "difficulty": "easy",
                "mistake_type": "conceptual",
                "explanation": "Profit = 625 - 500 = ₹125. Profit% = (125 / 500) × 100 = 25%.",
            },
            {
                "question_text": "A trader suffers a loss of 12% by selling an item for ₹880. What was the Cost Price (CP)?",
                "option_a": "₹980",
                "option_b": "₹1,000",
                "option_c": "₹1,050",
                "option_d": "₹950",
                "correct_answer": "b",
                "concept_id": concepts["Profit & Loss"].id,
                "prerequisite_concept_id": concepts["Percentage"].id,
                "difficulty": "medium",
                "mistake_type": "conceptual",
                "explanation": "SP = CP × (100 - Loss%)/100 → 880 = CP × (88/100) → CP = 880 × 100 / 88 = ₹1,000.",
            },
            {
                "question_text": "By selling a bicycle for ₹2,850, a shopkeeper gains 14%. What is the cost price?",
                "option_a": "₹2,400",
                "option_b": "₹2,500",
                "option_c": "₹2,600",
                "option_d": "₹2,450",
                "correct_answer": "b",
                "concept_id": concepts["Profit & Loss"].id,
                "prerequisite_concept_id": concepts["Percentage"].id,
                "difficulty": "medium",
                "mistake_type": "computational",
                "explanation": "CP = SP × 100 / (100 + Gain%) = 2850 × 100 / 114 = ₹2,500.",
            },
            {
                "question_text": "An item is marked at ₹1,500 and sold after a discount of 20%. What is the selling price?",
                "option_a": "₹1,200",
                "option_b": "₹1,250",
                "option_c": "₹1,300",
                "option_d": "₹1,150",
                "correct_answer": "a",
                "concept_id": concepts["Profit & Loss"].id,
                "prerequisite_concept_id": concepts["Percentage"].id,
                "difficulty": "easy",
                "mistake_type": "application",
                "explanation": "Discount = 20% of 1500 = ₹300. Selling Price = 1500 - 300 = ₹1,200.",
            },
            {
                "question_text": "If the cost price of 15 pens is equal to the selling price of 12 pens, find the profit percentage.",
                "option_a": "20%",
                "option_b": "25%",
                "option_c": "30%",
                "option_d": "15%",
                "correct_answer": "b",
                "concept_id": concepts["Profit & Loss"].id,
                "prerequisite_concept_id": concepts["Ratio"].id,
                "difficulty": "hard",
                "mistake_type": "conceptual",
                "explanation": "15 CP = 12 SP → SP/CP = 15/12 = 5/4. Profit = 5-4 = 1 part on 4 parts CP. Profit% = (1/4) × 100 = 25%.",
            },
            {
                "question_text": "A retailer buys 50 kg of rice at ₹40/kg. He sells 30 kg at a profit of 10% and the remaining 20 kg at a profit of 20%. Find his overall profit percentage.",
                "option_a": "14%",
                "option_b": "15%",
                "option_c": "16%",
                "option_d": "12%",
                "correct_answer": "a",
                "concept_id": concepts["Profit & Loss"].id,
                "prerequisite_concept_id": concepts["Percentage"].id,
                "difficulty": "hard",
                "mistake_type": "application",
                "explanation": "Total CP = 50 × 40 = ₹2000. Profit on 30kg = 30 × 40 × 0.10 = ₹120. Profit on 20kg = 20 × 40 × 0.20 = ₹160. Total Profit = ₹280. Overall Profit% = (280/2000) × 100 = 14%.",
            },
            {
                "question_text": "A shopkeeper offers two successive discounts of 10% and 20% on a watch. What is the single equivalent discount percentage?",
                "option_a": "30%",
                "option_b": "28%",
                "option_c": "25%",
                "option_d": "26%",
                "correct_answer": "b",
                "concept_id": concepts["Profit & Loss"].id,
                "prerequisite_concept_id": concepts["Percentage"].id,
                "difficulty": "hard",
                "mistake_type": "conceptual",
                "explanation": "Single equivalent discount = d1 + d2 - (d1 × d2)/100 = 10 + 20 - (200/100) = 30 - 2 = 28%.",
            },
        ]

        question_objs = []
        for qd in questions_data:
            q = Question(**qd)
            db.add(q)
            question_objs.append(q)

        db.commit()

        print("Seeding Users & Profiles...")
        # Password for all demo accounts: demo123
        hashed_pwd = hash_password("demo123")

        users_data = [
            {"name": "Rahul Sharma", "email": "rahul@demo.com", "role": "student", "class_name": "Class 10-A"},
            {"name": "Priya Patel", "email": "priya@demo.com", "role": "student", "class_name": "Class 10-A"},
            {"name": "Aman Verma", "email": "aman@demo.com", "role": "student", "class_name": "Class 10-A"},
            {"name": "Sneha Gupta", "email": "sneha@demo.com", "role": "student", "class_name": "Class 10-A"},
            {"name": "Arjun Kumar", "email": "arjun@demo.com", "role": "student", "class_name": "Class 10-A"},
            {"name": "Dr. Ramesh Sharma", "email": "teacher@demo.com", "role": "teacher", "class_name": None},
        ]

        students_map = {}
        for ud in users_data:
            u = User(
                name=ud["name"],
                email=ud["email"],
                password_hash=hashed_pwd,
                role=ud["role"],
            )
            db.add(u)
            db.commit()
            db.refresh(u)

            if ud["role"] == "student":
                s = Student(user_id=u.id, class_name=ud["class_name"])
                db.add(s)
                db.commit()
                db.refresh(s)
                students_map[ud["name"].split()[0].lower()] = s
            else:
                t = Teacher(user_id=u.id, subject="Mathematics")
                db.add(t)
                db.commit()

        print("Seeding Historical Assessment Scenarios for Class Analytics...")

        # 1. Priya: High performer (85% score, strong in all)
        _seed_student_history(db, students_map["priya"], accuracy_pattern={"Numbers": 1.0, "Fractions": 1.0, "Ratio": 0.8, "Percentage": 0.8, "Profit & Loss": 0.8})

        # 2. Aman: Struggles with Percentage & Profit/Loss (60% score)
        _seed_student_history(db, students_map["aman"], accuracy_pattern={"Numbers": 1.0, "Fractions": 0.8, "Ratio": 0.7, "Percentage": 0.4, "Profit & Loss": 0.3})

        # 3. Sneha: Moderate, weak in Ratio (65% score)
        _seed_student_history(db, students_map["sneha"], accuracy_pattern={"Numbers": 1.0, "Fractions": 0.8, "Ratio": 0.3, "Percentage": 0.6, "Profit & Loss": 0.5})

        # 4. Arjun: Low performer, weak in Numbers & Fractions (45% score)
        _seed_student_history(db, students_map["arjun"], accuracy_pattern={"Numbers": 0.4, "Fractions": 0.3, "Ratio": 0.4, "Percentage": 0.3, "Profit & Loss": 0.2})

        print("Database seeding completed successfully!")

    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
        raise e
    finally:
        db.close()


def _seed_student_history(db, student: Student, accuracy_pattern: dict):
    """Seed completed assessment and run AI diagnosis for historical students."""
    all_qs = db.query(Question).all()
    if not all_qs:
        return

    # Select 15 questions
    selected_qs = all_qs[:15]

    assessment = Assessment(
        student_id=student.id,
        title="Mathematics Diagnostic Assessment",
        total_questions=len(selected_qs),
        status="completed",
        created_at=datetime.now(timezone.utc) - timedelta(days=2),
    )
    db.add(assessment)
    db.commit()
    db.refresh(assessment)

    correct_count = 0
    for q in selected_qs:
        concept_name = q.concept.name
        acc = accuracy_pattern.get(concept_name, 0.5)

        # Predict correctness based on target accuracy pattern
        import random
        is_correct = (random.random() < acc)
        selected_ans = q.correct_answer if is_correct else ("b" if q.correct_answer != "b" else "a")

        if is_correct:
            correct_count += 1

        ans = Answer(
            assessment_id=assessment.id,
            question_id=q.id,
            selected_answer=selected_ans,
            is_correct=is_correct,
            mistake_type=None if is_correct else q.mistake_type,
        )
        db.add(ans)

    assessment.correct_count = correct_count
    assessment.score = round((correct_count / len(selected_qs)) * 100, 1)
    db.commit()

    # Run AI diagnosis
    diagnosis_engine.run_diagnosis(db, assessment)


if __name__ == "__main__":
    seed_database()
