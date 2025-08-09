from pydantic import BaseModel
from typing import Any, Dict, List, Optional, Union
from datetime import datetime

class ErrorResponse(BaseModel):
    """Standard error response schema"""
    error: str
    details: Optional[Union[Dict[str, Any], str]] = None
    path: Optional[str] = None
    timestamp: Optional[str] = None

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat() if v else None
        }

class SuccessResponse(BaseModel):
    """Standard success response schema"""
    message: str
    data: Optional[Any] = None
    timestamp: Optional[str] = None

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat() if v else None
        }

class PaginatedResponse(BaseModel):
    """Paginated response schema"""
    items: List[Any]
    total: int
    page: int
    size: int
    pages: int

class HealthCheckResponse(BaseModel):
    """Health check response schema"""
    status: str
    message: str
    timestamp: Optional[str] = None

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat() if v else None
        } 