"""
Recommendation Engine — Stage 5 of the AI Diagnosis Pipeline.

Generates targeted learning interventions based on the diagnosed root cause:
- Learning content (explanations, examples, key points)
- Practice questions from the question bank
- Re-test plan
"""

import json
from sqlalchemy.orm import Session
from app.models.question import Question
from app.models.concept import Concept
from app.models.diagnosis import Intervention


# Pre-built learning content for each concept
LEARNING_CONTENT = {
    "Numbers": {
        "title": "Understanding Numbers & Number Systems",
        "explanation": (
            "Numbers form the foundation of all mathematics. Understanding different types of numbers "
            "(natural, whole, integers, rational, irrational) and their properties is essential for "
            "all higher mathematical concepts.\n\n"
            "Key operations: Addition, Subtraction, Multiplication, Division\n"
            "Properties: Commutative, Associative, Distributive\n\n"
            "A strong grasp of number sense helps with estimation, comparison, and mental math."
        ),
        "examples": [
            {
                "title": "Number Properties",
                "problem": "Is 3 × (4 + 5) = 3 × 4 + 3 × 5?",
                "solution": "Yes! This is the Distributive Property. 3 × 9 = 27, and 12 + 15 = 27. ✓"
            },
            {
                "title": "Order of Operations",
                "problem": "Calculate: 8 + 2 × 5",
                "solution": "First multiply: 2 × 5 = 10. Then add: 8 + 10 = 18. (Not 50!)"
            },
        ],
        "key_points": [
            "Always follow BODMAS/PEMDAS order of operations",
            "Understand place value for large number operations",
            "Practice mental math for quick estimation",
            "Know the difference between rational and irrational numbers",
        ],
    },
    "Fractions": {
        "title": "Mastering Fractions — The Building Block",
        "explanation": (
            "Fractions represent parts of a whole. They are written as a/b where 'a' is the "
            "numerator (parts taken) and 'b' is the denominator (total equal parts).\n\n"
            "Understanding fractions is CRUCIAL because:\n"
            "• Ratios are comparisons using fractions\n"
            "• Percentages are fractions with denominator 100\n"
            "• Profit/Loss calculations rely on fractional reasoning\n\n"
            "Common operations:\n"
            "• Addition/Subtraction: Need common denominators\n"
            "• Multiplication: Multiply numerators and denominators\n"
            "• Division: Multiply by reciprocal\n"
            "• Conversion: Between fractions, decimals, and percentages"
        ),
        "examples": [
            {
                "title": "Adding Fractions",
                "problem": "Calculate: 2/3 + 1/4",
                "solution": "LCM of 3 and 4 is 12. Convert: 8/12 + 3/12 = 11/12"
            },
            {
                "title": "Fraction to Percentage",
                "problem": "Convert 3/5 to a percentage",
                "solution": "3/5 × 100 = 60%. This is why fractions and percentages are connected!"
            },
            {
                "title": "Fraction of a Quantity",
                "problem": "Find 2/5 of 250",
                "solution": "250 × 2/5 = 250 × 2 ÷ 5 = 500 ÷ 5 = 100"
            },
        ],
        "key_points": [
            "Always simplify fractions to their lowest terms",
            "Find LCM for adding/subtracting fractions with different denominators",
            "To divide fractions, multiply by the reciprocal (flip and multiply)",
            "Fractions, decimals, and percentages are three ways to express the same value",
            "Practice converting between fractions and percentages — this skill is used everywhere",
        ],
    },
    "Ratio": {
        "title": "Understanding Ratios & Proportions",
        "explanation": (
            "A ratio compares two or more quantities. It's essentially a fraction that shows "
            "the relationship between quantities.\n\n"
            "Ratio a:b means for every 'a' units of one quantity, there are 'b' units of another.\n\n"
            "Key concepts:\n"
            "• Simplifying ratios (like simplifying fractions)\n"
            "• Equivalent ratios\n"
            "• Dividing quantities in a given ratio\n"
            "• Direct and inverse proportion"
        ),
        "examples": [
            {
                "title": "Simplifying Ratios",
                "problem": "Simplify the ratio 15:25",
                "solution": "GCD of 15 and 25 is 5. So 15:25 = 3:5"
            },
            {
                "title": "Dividing in a Ratio",
                "problem": "Divide 600 in the ratio 2:3",
                "solution": "Total parts = 2+3 = 5. Each part = 600/5 = 120. So: 240 and 360."
            },
        ],
        "key_points": [
            "Ratios are based on fractional thinking — master fractions first",
            "Always simplify ratios using GCD",
            "To divide a quantity in ratio a:b, total parts = a+b",
            "Proportion means two ratios are equal: a/b = c/d",
        ],
    },
    "Percentage": {
        "title": "Percentages — Fractions of 100",
        "explanation": (
            "A percentage is a fraction with denominator 100. The word 'percent' literally means "
            "'per hundred'.\n\n"
            "Understanding percentages requires strong fraction skills because:\n"
            "• Converting to percentage = multiplying fraction by 100\n"
            "• Finding percentage of a quantity = fraction multiplication\n"
            "• Percentage change = fractional change × 100\n\n"
            "Common applications:\n"
            "• Discounts and markups in shopping\n"
            "• Interest rates in banking\n"
            "• Data analysis and statistics"
        ),
        "examples": [
            {
                "title": "Finding Percentage",
                "problem": "What is 35% of 800?",
                "solution": "35% of 800 = (35/100) × 800 = 0.35 × 800 = 280"
            },
            {
                "title": "Percentage Increase",
                "problem": "A price goes from ₹200 to ₹250. Find the % increase.",
                "solution": "Increase = 50. % increase = (50/200) × 100 = 25%"
            },
        ],
        "key_points": [
            "Percentage = (Part/Whole) × 100",
            "To find X% of Y: multiply Y by X/100",
            "Percentage change = (Change/Original) × 100",
            "Fractions → Percentages: multiply by 100",
        ],
    },
    "Profit & Loss": {
        "title": "Profit & Loss — Applied Mathematics",
        "explanation": (
            "Profit & Loss problems apply fraction and percentage concepts to business scenarios.\n\n"
            "Key terms:\n"
            "• Cost Price (CP): The price at which an item is bought\n"
            "• Selling Price (SP): The price at which an item is sold\n"
            "• Profit = SP - CP (when SP > CP)\n"
            "• Loss = CP - SP (when CP > SP)\n"
            "• Profit% = (Profit/CP) × 100\n"
            "• Loss% = (Loss/CP) × 100\n\n"
            "This topic heavily relies on percentages and fractions."
        ),
        "examples": [
            {
                "title": "Finding Profit %",
                "problem": "An item bought at ₹400 is sold at ₹500. Find profit %.",
                "solution": "Profit = 500-400 = 100. Profit% = (100/400)×100 = 25%"
            },
            {
                "title": "Finding SP from Profit %",
                "problem": "CP = ₹600, Profit = 20%. Find SP.",
                "solution": "SP = CP × (1 + P/100) = 600 × 1.20 = ₹720"
            },
        ],
        "key_points": [
            "Profit/Loss is always calculated on Cost Price",
            "SP = CP × (1 + Profit%/100) for profit",
            "SP = CP × (1 - Loss%/100) for loss",
            "Successive discounts: apply one after another, not add them",
        ],
    },
}


class RecommendationEngine:
    """Generates personalized learning recommendations."""

    def generate(
        self,
        db: Session,
        student_id: int,
        diagnosis_id: int,
        root_concept_id: int,
    ) -> dict:
        """
        Generate learning recommendation and practice questions.

        Returns:
            dict with intervention details, learning content, and practice question IDs
        """
        concept = db.query(Concept).filter(Concept.id == root_concept_id).first()
        if not concept:
            return {"error": "Concept not found"}

        concept_name = concept.name

        # Get learning content
        learning_content = LEARNING_CONTENT.get(concept_name, {
            "title": f"Understanding {concept_name}",
            "explanation": f"Study material for {concept_name}.",
            "examples": [],
            "key_points": [f"Practice {concept_name} concepts regularly."],
        })

        # Get practice questions for this concept
        practice_questions = (
            db.query(Question)
            .filter(Question.concept_id == root_concept_id)
            .order_by(Question.difficulty)
            .all()
        )

        practice_q_ids = [q.id for q in practice_questions]

        # Build recommendation text
        recommendation = (
            f"Based on the diagnosis, we recommend focusing on '{concept_name}'. "
            f"This concept is a prerequisite for several topics where you've shown difficulty. "
            f"Review the learning material, work through the examples, and practice with "
            f"the provided questions. Once you feel confident, take the re-assessment to "
            f"verify your improvement."
        )

        # Create intervention record
        intervention = Intervention(
            student_id=student_id,
            diagnosis_id=diagnosis_id,
            concept_id=root_concept_id,
            recommendation=recommendation,
            practice_questions=json.dumps(practice_q_ids),
            learning_content=json.dumps(learning_content),
            completed=False,
        )
        db.add(intervention)
        db.commit()
        db.refresh(intervention)

        return {
            "intervention_id": intervention.id,
            "concept_name": concept_name,
            "concept_id": root_concept_id,
            "recommendation": recommendation,
            "learning_content": learning_content,
            "practice_questions": [
                {
                    "id": q.id,
                    "question_text": q.question_text,
                    "option_a": q.option_a,
                    "option_b": q.option_b,
                    "option_c": q.option_c,
                    "option_d": q.option_d,
                    "difficulty": q.difficulty,
                }
                for q in practice_questions
            ],
            "completed": False,
        }
