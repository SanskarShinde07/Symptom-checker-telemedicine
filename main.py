"""
FastAPI application entry point for Symptom Checker service.

IMPORTANT MEDICAL SAFETY NOTES:
- This is not a medical diagnosis.
- Rules must be verified by a licensed doctor.
- Probabilities are placeholders.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from symptom_checker.api import router
from symptom_checker.utils import logger

# Create FastAPI application
app = FastAPI(
    title="Symptom Checker API",
    description="""
    A medical symptom evaluation engine for telemedicine applications.
    
    **⚠️ IMPORTANT**: This is not a medical diagnosis system.
    All assessments must be verified by licensed healthcare professionals.
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Add CORS middleware (adjust origins for production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include router
app.include_router(router)


@app.on_event("startup")
async def startup_event():
    """Log startup event."""
    logger.info("Symptom Checker API starting up...")


@app.on_event("shutdown")
async def shutdown_event():
    """Log shutdown event."""
    logger.info("Symptom Checker API shutting down...")


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Symptom Checker API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/health",
        "endpoint": "/api/symptom-check",
        "warning": "This is not a medical diagnosis system. Always consult healthcare professionals."
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )


