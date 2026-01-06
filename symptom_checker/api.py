"""
FastAPI router for symptom checker endpoints.

IMPORTANT MEDICAL SAFETY NOTES:
- This is not a medical diagnosis.
- Rules must be verified by a licensed doctor.
- Probabilities are placeholders.
"""

from fastapi import APIRouter, HTTPException, status
from fastapi.responses import JSONResponse
from typing import Dict, Any

from .models import UserInput, SymptomCheckResponse
from .processor import evaluate_symptoms
from .utils import logger

router = APIRouter(
    prefix="/api",
    tags=["symptom-checker"],
    responses={
        400: {"description": "Bad Request"},
        500: {"description": "Internal Server Error"},
    },
)


@router.post(
    "/symptom-check",
    response_model=SymptomCheckResponse,
    status_code=status.HTTP_200_OK,
    summary="Evaluate symptoms and get condition assessment",
    description="""
    Accepts user medical inputs and returns:
    - Ranked list of likely conditions with confidence scores
    - Urgency level assessment
    - Recommended next step
    - Summary for doctor handover
    
    **IMPORTANT**: This is not a medical diagnosis. 
    All assessments must be verified by a licensed healthcare professional.
    """,
)
async def symptom_check(user_input: UserInput) -> SymptomCheckResponse:
    """
    POST endpoint for symptom checking.
    
    Args:
        user_input: UserInput model with patient information and symptoms
        
    Returns:
        SymptomCheckResponse with complete assessment
        
    Raises:
        HTTPException: If processing fails
    """
    try:
        logger.info(f"Received symptom check request: age={user_input.age}, symptoms={len(user_input.symptoms)}")
        
        # Validate input (Pydantic handles basic validation)
        if not user_input.symptoms:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="At least one symptom is required"
            )
        
        # Process symptoms
        response = evaluate_symptoms(user_input)
        
        logger.info(
            f"Symptom check completed: urgency={response.urgency_level.value}, "
            f"recommendation={response.recommendation.value}, "
            f"conditions={len(response.conditions)}"
        )
        
        return response
        
    except ValueError as e:
        logger.error(f"Validation error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid input: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Unexpected error during symptom check: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while processing your request. Please try again later."
        )


@router.get(
    "/health",
    status_code=status.HTTP_200_OK,
    summary="Health check endpoint",
)
async def health_check() -> Dict[str, Any]:
    """
    Health check endpoint to verify service is running.
    
    Returns:
        Dictionary with health status
    """
    return {
        "status": "healthy",
        "service": "symptom-checker",
        "version": "1.0.0"
    }


