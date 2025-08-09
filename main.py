from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from database import create_db_and_tables
from routers import shop, user
from middleware.exceptions import BillingSoftwareException, handle_billing_exception
from schemas.responses import ErrorResponse, HealthCheckResponse
from middleware.utils import clean_validation_errors, safe_serialize
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Billing Software API",
    description="A comprehensive billing software backend API",
    version="1.0.0"
)

@app.on_event("startup")
def on_startup():
    create_db_and_tables()
    logger.info("Application started successfully")

@app.on_event("shutdown")
def on_shutdown():
    logger.info("Application shutting down")

# Global exception handlers
@app.exception_handler(BillingSoftwareException)
async def billing_exception_handler(request: Request, exc: BillingSoftwareException):
    """Handle custom billing software exceptions"""
    logger.error(f"BillingSoftwareException: {exc.message}")
    error_response = ErrorResponse(
        error=exc.message,
        details=safe_serialize(exc.details),
        path=request.url.path,
        timestamp=datetime.utcnow().isoformat()
    )
    return JSONResponse(
        status_code=exc.status_code,
        content=error_response.dict(exclude_none=True)
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle Pydantic validation errors"""
    logger.error(f"Validation error: {exc.errors()}")
    
    # Clean and serialize validation errors
    cleaned_errors = clean_validation_errors(exc.errors())
    
    error_response = ErrorResponse(
        error="Validation error",
        details={"validation_errors": cleaned_errors},
        path=request.url.path,
        timestamp=datetime.utcnow().isoformat()
    )
    return JSONResponse(
        status_code=422,
        content=error_response.dict(exclude_none=True)
    )

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions"""
    logger.error(f"HTTPException: {exc.detail}")
    
    # Ensure error is a string
    error_message = str(exc.detail) if exc.detail else "HTTP error occurred"
    
    error_response = ErrorResponse(
        error=error_message,
        path=request.url.path,
        timestamp=datetime.utcnow().isoformat()
    )
    return JSONResponse(
        status_code=exc.status_code,
        content=error_response.dict(exclude_none=True)
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle all other exceptions"""
    logger.error(f"Unexpected error: {str(exc)}", exc_info=True)
    error_response = ErrorResponse(
        error="Internal server error",
        details={
            "message": "An unexpected error occurred",
            "error_type": exc.__class__.__name__,
            "error_message": str(exc)
        },
        path=request.url.path,
        timestamp=datetime.utcnow().isoformat()
    )
    return JSONResponse(
        status_code=500,
        content=error_response.dict(exclude_none=True)
    )

# Health check endpoint
@app.get("/health", response_model=HealthCheckResponse)
async def health_check():
    """Health check endpoint"""
    return HealthCheckResponse(
        status="healthy",
        message="Billing Software API is running",
        timestamp=datetime.utcnow().isoformat()
    )

# Include routers
app.include_router(shop.router)
app.include_router(user.router)
