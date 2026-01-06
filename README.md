# Symptom Checker Engine

A complete backend module for telemedicine applications that provides rule-based symptom evaluation and condition assessment.

## ⚠️ IMPORTANT MEDICAL SAFETY NOTES

**This is not a medical diagnosis system.**

- All rules and probabilities are **placeholders** and must be verified by licensed medical professionals
- This system is for **educational and demonstration purposes only**
- **Never use this system for actual medical diagnosis or treatment decisions**
- Always consult with qualified healthcare providers for medical concerns

## Features

- ✅ Accepts comprehensive user medical inputs (age, sex, symptoms, duration, severity, risk factors, etc.)
- ✅ Rule-based triage system with red-flag symptom detection
- ✅ Symptom-to-condition mapping with confidence scoring
- ✅ Urgency level assessment (normal / moderate / red-flag emergency)
- ✅ Recommended next steps (home care / doctor consult / emergency)
- ✅ Doctor handover summary generation
- ✅ Fully structured Pydantic models for type safety
- ✅ Comprehensive logging and error handling
- ✅ Unit tests with pytest

## Project Structure

```
symptom_checker_project/
├── symptom_checker/
│   ├── __init__.py          # Module initialization
│   ├── models.py            # Pydantic data models
│   ├── rules.py             # Condition mappings and red-flag rules
│   ├── processor.py         # Core evaluation logic
│   ├── api.py               # FastAPI router endpoints
│   └── utils.py             # Logging and helper functions
├── tests/
│   ├── __init__.py
│   └── test_processor.py    # Unit tests
├── main.py                  # FastAPI application entry point
├── requirements.txt         # Python dependencies
└── README.md                # This file
```

## Installation

### Prerequisites

- Python 3.10 or higher
- pip (Python package manager)

### Setup

1. **Clone or navigate to the project directory:**

```bash
cd symptom_checker_project
```

2. **Create a virtual environment (recommended):**

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies:**

```bash
pip install -r requirements.txt
```

## Usage

### Running the FastAPI Server

Start the development server:

```bash
python main.py
```

Or using uvicorn directly:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- **API Base URL:** `http://localhost:8000`
- **API Documentation:** `http://localhost:8000/docs` (Swagger UI)
- **Alternative Docs:** `http://localhost:8000/redoc` (ReDoc)

### API Endpoints

#### POST `/api/symptom-check`

Evaluate symptoms and get condition assessment.

**Request Body:**
```json
{
  "age": 35,
  "sex": "male",
  "symptoms": ["fever", "cough", "headache"],
  "duration": "3 days",
  "severity": "moderate",
  "risk_factors": ["smoking"],
  "existing_conditions": ["hypertension"],
  "medications": ["aspirin"]
}
```

**Response:**
```json
{
  "conditions": [
    {
      "condition": "Common Cold",
      "confidence": 0.75,
      "matching_symptoms": ["cough", "fever", "headache"],
      "reasoning": "Matched 3 symptoms: cough, fever, headache"
    }
  ],
  "urgency_level": "normal",
  "recommendation": "home care",
  "summary": "35-year-old moderate with 3 days moderate symptoms: fever, cough, headache. Top condition: Common Cold (confidence: 0.75). Urgency: normal.",
  "timestamp": "2024-01-15T10:30:00.123456+00:00"
}
```

#### GET `/api/health`

Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "service": "symptom-checker",
  "version": "1.0.0"
}
```

### Example API Calls

#### Using cURL:

```bash
curl -X POST "http://localhost:8000/api/symptom-check" \
  -H "Content-Type: application/json" \
  -d '{
    "age": 35,
    "sex": "male",
    "symptoms": ["fever", "cough", "headache"],
    "duration": "3 days",
    "severity": "moderate"
  }'
```

#### Using Python:

```python
import requests

response = requests.post(
    "http://localhost:8000/api/symptom-check",
    json={
        "age": 35,
        "sex": "male",
        "symptoms": ["fever", "cough", "headache"],
        "duration": "3 days",
        "severity": "moderate"
    }
)

print(response.json())
```

## Running Tests

Run all tests:

```bash
pytest tests/ -v
```

Run with coverage:

```bash
pytest tests/ --cov=symptom_checker --cov-report=html
```

### Test Cases

The test suite includes:

1. **Normal symptoms → normal recommendation**: Tests typical common cold scenario
2. **Red-flag symptoms → emergency**: Tests emergency scenarios (chest pain, difficulty breathing)
3. **Ambiguous symptoms → low confidence**: Tests vague symptoms that require doctor consultation

## Module Components

### `models.py`

Pydantic models for data validation:
- `UserInput`: Input model with validation
- `ConditionResult`: Single condition assessment result
- `SymptomCheckResponse`: Complete response model

### `rules.py`

Rule-based logic:
- `RED_FLAG_SYMPTOMS`: Set of emergency symptoms
- `COMMON_CONDITIONS`: Database of 12+ common conditions
- `SYMPTOM_CONDITION_MAP`: Many-to-many symptom-to-condition mapping
- Helper functions for red-flag detection

### `processor.py`

Core evaluation engine:
- `extract_features()`: Extract features from user input
- `score_conditions()`: Score and rank conditions
- `detect_red_flags()`: Detect emergency symptoms
- `generate_recommendation()`: Generate next-step recommendation
- `evaluate_symptoms()`: Master function orchestrating the process

### `api.py`

FastAPI router:
- `POST /api/symptom-check`: Main symptom evaluation endpoint
- `GET /api/health`: Health check endpoint
- Error handling and logging

### `utils.py`

Utilities:
- Logging setup and configuration
- Timestamp generation
- Symptom normalization
- Age-based risk factor calculation

## Configuration

### Logging

Logging is configured in `utils.py`. To customize:

```python
from symptom_checker.utils import setup_logging

logger = setup_logging(
    level=logging.DEBUG,
    log_file="symptom_checker.log"
)
```

## Next Steps for Production

### Clinical Validation

1. **Medical Expert Review**: All rules and condition mappings must be reviewed by licensed physicians
2. **Clinical Testing**: Validate against real patient cases (with proper IRB approval)
3. **Regulatory Compliance**: Ensure compliance with medical device regulations (FDA, CE marking, etc.)

### Dataset Expansion

1. **Expand Condition Database**: Add more conditions with verified symptom mappings
2. **Incorporate Medical Literature**: Use evidence-based medicine sources
3. **Machine Learning Integration**: Consider ML models trained on clinical datasets
4. **Symptom Normalization**: Implement NLP for better symptom parsing
5. **Multi-language Support**: Add support for multiple languages

### Technical Enhancements

1. **Database Integration**: Store assessments and outcomes for learning
2. **Caching**: Implement Redis for frequently accessed condition mappings
3. **Rate Limiting**: Add rate limiting for API endpoints
4. **Authentication**: Add user authentication and authorization
5. **Monitoring**: Integrate with monitoring tools (Prometheus, Grafana)
6. **CI/CD**: Set up continuous integration and deployment pipelines

### Medical Safety Improvements

1. **Disclaimers**: Add prominent medical disclaimers in UI
2. **Audit Logging**: Log all assessments for review
3. **Version Control**: Track rule changes and their impact
4. **Fallback Mechanisms**: Always default to "consult doctor" when uncertain
5. **Regular Updates**: Schedule regular medical expert reviews

## Development

### Code Style

This project follows PEP 8 style guidelines. Consider using:
- `black` for code formatting
- `flake8` or `pylint` for linting
- `mypy` for type checking

### Contributing

1. Create a feature branch
2. Make your changes
3. Add/update tests
4. Ensure all tests pass
5. Submit a pull request

## License

This project is for educational and demonstration purposes. Please ensure proper medical validation before any clinical use.

## Support

For questions or issues, please refer to the project documentation or consult with medical and technical experts.

---

**Remember: This is not a medical diagnosis system. Always consult qualified healthcare professionals for medical concerns.**


