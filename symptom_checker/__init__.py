"""
Symptom Checker Module

A medical symptom evaluation engine for telemedicine applications.
This module provides rule-based triage and condition assessment.

IMPORTANT MEDICAL SAFETY NOTES:
- This is not a medical diagnosis.
- Rules must be verified by a licensed doctor.
- Probabilities are placeholders.
"""

__version__ = "1.0.0"

from .models import UserInput, ConditionResult, SymptomCheckResponse
from .processor import evaluate_symptoms
from .api import router

__all__ = [
    "UserInput",
    "ConditionResult",
    "SymptomCheckResponse",
    "evaluate_symptoms",
    "router",
]


