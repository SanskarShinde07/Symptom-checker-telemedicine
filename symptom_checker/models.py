"""
Pydantic models for symptom checker input and output.

IMPORTANT MEDICAL SAFETY NOTES:
- This is not a medical diagnosis.
- Rules must be verified by a licensed doctor.
- Probabilities are placeholders.
"""

from typing import List, Optional
from enum import Enum
from pydantic import BaseModel, Field, validator


class Sex(str, Enum):
    """Patient sex/gender options."""
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"


class Severity(str, Enum):
    """Symptom severity levels."""
    MILD = "mild"
    MODERATE = "moderate"
    SEVERE = "severe"


class UrgencyLevel(str, Enum):
    """Urgency assessment levels."""
    NORMAL = "normal"
    MODERATE = "moderate"
    RED_FLAG_EMERGENCY = "red-flag emergency"


class Recommendation(str, Enum):
    """Recommended next steps."""
    HOME_CARE = "home care"
    DOCTOR_CONSULT = "doctor consult"
    EMERGENCY = "emergency"


class UserInput(BaseModel):
    """User input model for symptom checking."""
    age: int = Field(..., ge=0, le=150, description="Patient age in years")
    sex: Sex = Field(..., description="Patient sex/gender")
    symptoms: List[str] = Field(..., min_items=1, description="List of symptoms")
    duration: str = Field(..., description="Duration of symptoms (e.g., '2 days', '1 week')")
    risk_factors: List[str] = Field(default_factory=list, description="Risk factors")
    existing_conditions: Optional[List[str]] = Field(
        default=None, description="Existing medical conditions"
    )
    medications: Optional[List[str]] = Field(
        default=None, description="Current medications"
    )

    @validator("symptoms")
    def validate_symptoms(cls, v):
        """Ensure symptoms are non-empty strings."""
        if not v or not all(isinstance(s, str) and s.strip() for s in v):
            raise ValueError("Symptoms must be non-empty strings")
        return [s.strip().lower() for s in v]

    class Config:
        """Pydantic configuration."""
        use_enum_values = True
        json_schema_extra = {
            "example": {
                "age": 35,
                "sex": "male",
                "symptoms": ["fever", "cough", "headache"],
                "duration": "3 days",
                "risk_factors": ["smoking"],
                "existing_conditions": ["hypertension"],
                "medications": ["aspirin"]
            }
        }


class ConditionResult(BaseModel):
    """Result for a single condition assessment."""
    condition: str = Field(..., description="Condition name")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score (0-1)")
    matching_symptoms: List[str] = Field(..., description="Symptoms that match this condition")
    reasoning: str = Field(..., description="Brief reasoning for this assessment")

    class Config:
        """Pydantic configuration."""
        json_schema_extra = {
            "example": {
                "condition": "Common Cold",
                "confidence": 0.75,
                "matching_symptoms": ["cough", "fever", "headache"],
                "reasoning": "Multiple common symptoms present"
            }
        }


class SymptomCheckResponse(BaseModel):
    """Complete response from symptom checker."""
    conditions: List[ConditionResult] = Field(..., description="Ranked list of likely conditions")
    urgency_level: UrgencyLevel = Field(..., description="Assessed urgency level")
    recommendation: Recommendation = Field(..., description="Recommended next step")
    summary: str = Field(..., description="Short summary for doctor handover")
    timestamp: str = Field(..., description="Timestamp of assessment")
    severity: str = Field(..., description="Assessed severity level (mild/moderate/severe)")
    treatment_categories: Optional[List[str]] = Field(
        default=None,
        description="Safe treatment category suggestions (only for mild cases, None otherwise)"
    )
    watch_for: Optional[List[str]] = Field(
        default=None,
        description="Symptoms or conditions to monitor for follow-up (mild/moderate cases only, None for severe)"
    )

    class Config:
        """Pydantic configuration."""
        json_schema_extra = {
            "example": {
                "conditions": [
                    {
                        "condition": "Common Cold",
                        "confidence": 0.75,
                        "matching_symptoms": ["cough", "fever"],
                        "reasoning": "Typical viral symptoms"
                    }
                ],
                "urgency_level": "normal",
                "recommendation": "home care",
                "summary": "35-year-old male with 3-day mild symptoms: fever, cough, headache. Low urgency.",
                "timestamp": "2024-01-15T10:30:00Z",
                "severity": "mild",
                "treatment_categories": ["General fever-relief medicine (non-prescription)", "Hydration and rest"],
                "watch_for": ["Fever lasting more than 3 days", "Cough becoming severe"]
            }
        }

