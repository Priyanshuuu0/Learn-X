"""
AI Diagnosis Engine — Main Orchestrator.

Coordinates the 5-stage diagnosis pipeline:
    1. Feature Extraction
    2. Pattern Detection
    3. Root Cause Inference
    4. Confidence Scoring
    5. Recommendation Generation

This is the single entry point for running diagnosis on an assessment.
Architecture supports future replacement of rule-based stages with ML models.
"""

import json
from sqlalchemy.orm import Session
from app.models.assessment import Assessment
from app.models.diagnosis import Diagnosis
from app.knowledge_graph.graph import KnowledgeGraph
from app.ai.feature_extractor import FeatureExtractor
from app.ai.pattern_detector import PatternDetector
from app.ai.root_cause_analyzer import RootCauseAnalyzer
from app.ai.recommendation_engine import RecommendationEngine


class DiagnosisEngine:
    """
    Main AI diagnosis engine.

    Pipeline:
        Assessment Data → Feature Extraction → Pattern Detection
        → Root Cause Inference → Confidence Score → Recommendation
    """

    def __init__(self):
        self.feature_extractor = FeatureExtractor()
        self.pattern_detector = PatternDetector()
        self.root_cause_analyzer = RootCauseAnalyzer()
        self.recommendation_engine = RecommendationEngine()

    def run_diagnosis(self, db: Session, assessment: Assessment) -> dict:
        """
        Run the complete diagnosis pipeline on a submitted assessment.

        Args:
            db: Database session
            assessment: Completed assessment with loaded answers

        Returns:
            dict with diagnosis results including root cause, confidence,
            patterns, and recommendations.
        """
        # Build knowledge graph from database
        kg = KnowledgeGraph(db)

        # Stage 1: Feature Extraction
        features = self.feature_extractor.extract(assessment)

        # Stage 2: Pattern Detection
        patterns = self.pattern_detector.detect(features, kg)

        # Stage 3 & 4: Root Cause Analysis + Confidence Scoring
        root_cause = self.root_cause_analyzer.analyze(features, patterns, kg)

        if root_cause["root_concept_id"] is None:
            # No diagnosis needed — student did well
            return {
                "diagnosis": None,
                "message": "No significant learning gaps detected.",
                "features": features,
                "patterns": [],
            }

        # Build weakness details
        weaknesses = []
        for cid, stats in features["concept_errors"].items():
            if stats["error_rate"] > 30:
                severity = "high" if stats["error_rate"] > 60 else "medium" if stats["error_rate"] > 40 else "low"
                weaknesses.append({
                    "concept_name": stats["concept_name"],
                    "error_count": stats["errors"],
                    "error_rate": stats["error_rate"],
                    "severity": severity,
                })

        # Build pattern details for storage
        pattern_details = [
            {
                "pattern_type": p["pattern_type"],
                "description": p["description"],
                "affected_concepts": p["affected_concepts"],
                "evidence_score": p["evidence_score"],
            }
            for p in patterns
        ]

        # Save diagnosis to database
        diagnosis = Diagnosis(
            student_id=assessment.student_id,
            assessment_id=assessment.id,
            root_concept_id=root_cause["root_concept_id"],
            confidence=root_cause["confidence"],
            reason=root_cause["reason"],
            detected_weaknesses=json.dumps(weaknesses),
            pattern_details=json.dumps(pattern_details),
        )
        db.add(diagnosis)
        db.commit()
        db.refresh(diagnosis)

        # Stage 5: Generate recommendations
        recommendation = self.recommendation_engine.generate(
            db=db,
            student_id=assessment.student_id,
            diagnosis_id=diagnosis.id,
            root_concept_id=root_cause["root_concept_id"],
        )

        # Get prerequisite chain for visualization
        prereq_chain = kg.get_prerequisite_chain(root_cause["root_concept_id"])

        return {
            "diagnosis": {
                "id": diagnosis.id,
                "assessment_id": assessment.id,
                "root_concept_name": root_cause["root_concept_name"],
                "root_concept_id": root_cause["root_concept_id"],
                "confidence": root_cause["confidence"],
                "confidence_label": root_cause["confidence_label"],
                "reason": root_cause["reason"],
                "detected_weaknesses": weaknesses,
                "patterns": pattern_details,
                "prerequisite_chain": prereq_chain,
                "scoring_breakdown": root_cause["scoring_breakdown"],
            },
            "recommendation": recommendation,
            "features": features,
        }


# Singleton instance
diagnosis_engine = DiagnosisEngine()
