"""
Utility functions for logging, timestamps, and helpers.

IMPORTANT MEDICAL SAFETY NOTES:
- This is not a medical diagnosis.
- Rules must be verified by a licensed doctor.
- Probabilities are placeholders.
"""

import logging
import sys
from datetime import datetime, timezone
from typing import Optional, List


def setup_logging(
    level: int = logging.INFO,
    log_file: Optional[str] = None,
    logger_name: str = "symptom_checker"
) -> logging.Logger:
    """
    Set up logging configuration for the symptom checker module.
    
    Args:
        level: Logging level (default: INFO)
        log_file: Optional file path for file logging
        logger_name: Name of the logger
        
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(logger_name)
    logger.setLevel(level)
    
    # Avoid duplicate handlers
    if logger.handlers:
        return logger
    
    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # File handler (if specified)
    if log_file:
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger


def get_timestamp() -> str:
    """
    Get current timestamp in ISO 8601 format with UTC timezone.
    
    Returns:
        ISO 8601 formatted timestamp string
    """
    return datetime.now(timezone.utc).isoformat()


def normalize_symptom(symptom: str) -> str:
    """
    Normalize symptom string (lowercase, strip whitespace).
    
    Args:
        symptom: Raw symptom string
        
    Returns:
        Normalized symptom string
    """
    return symptom.lower().strip()


def normalize_symptoms(symptoms: List[str]) -> List[str]:
    """
    Normalize a list of symptom strings.
    
    Args:
        symptoms: List of symptom strings
        
    Returns:
        List of normalized symptom strings
    """
    return [normalize_symptom(s) for s in symptoms]


def calculate_age_risk_factor(age: int) -> float:
    """
    Calculate age-based risk multiplier.
    Higher risk for very young (< 2) or elderly (> 65).
    
    Args:
        age: Patient age in years
        
    Returns:
        Risk multiplier (1.0 = normal, > 1.0 = increased risk)
    """
    if age < 2:
        return 1.5  # Infants at higher risk
    elif age > 65:
        return 1.3  # Elderly at higher risk
    else:
        return 1.0


def format_duration_for_analysis(duration: str) -> str:
    """
    Extract key duration terms for analysis.
    
    Args:
        duration: Duration string (e.g., "2 days", "1 week")
        
    Returns:
        Normalized duration term
    """
    duration_lower = duration.lower()
    
    if "hour" in duration_lower or "hours" in duration_lower:
        return "hours"
    elif "day" in duration_lower or "days" in duration_lower:
        return "days"
    elif "week" in duration_lower or "weeks" in duration_lower:
        return "weeks"
    elif "month" in duration_lower or "months" in duration_lower:
        return "months"
    else:
        return "unknown"


# Initialize default logger
logger = setup_logging()


