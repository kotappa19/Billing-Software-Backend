from pydantic import BaseModel, Field, validator
import re
from typing import Optional
from datetime import datetime

class UserCreate(BaseModel):
    name: str = Field(..., min_length=3, max_length=100, description="User name (3-100 characters)")
    email: str = Field(..., min_length=10, max_length=100, format="email", description="Email must be a valid email address")
    password: str = Field(..., min_length=8, max_length=100, description="Password must be at least 8 characters long")
    phone_number: str = Field(..., min_length=10, max_length=15, description="Phone number must be 10 digits long")

    @validator('email')
    def validate_email(cls, v):
        if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', v):
            raise ValueError('Invalid email address')
        return v.strip()
    
    @validator('password')
    def validate_password(cls, v):
        if not re.match(r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{8,}$', v):
            raise ValueError('Password must contain at least 8 characters, one uppercase letter, one lowercase letter, one number, and one special character')
        return v.strip()

    @validator('name')
    def validate_name(cls, v):
        if not v.strip():
            raise ValueError('User name cannot be empty or contain only whitespace')
        if not re.match(r'^[a-zA-Z0-9\s\-_\.]+$', v):
            raise ValueError('User name can only contain letters, numbers, spaces, hyphens, underscores, and dots')
        return v.strip()

    @validator('phone_number')
    def validate_phone_number(cls, v):
        if not v.strip():
            raise ValueError('Phone number cannot be empty')
        
        # Check if phone number starts with +
        if not v.strip().startswith('+'):
            raise ValueError('Phone number must start with + symbol')
        
        # Remove + and any spaces, dashes, or parentheses
        phone_clean = re.sub(r'[\s\-\(\)]', '', v.strip()[1:])
        
        if not phone_clean.isdigit():
            raise ValueError('Phone number can only contain digits after the + symbol')
        
        if len(phone_clean) < 10 or len(phone_clean) > 15:
            raise ValueError('Phone number must be between 10 and 15 digits (excluding + symbol)')
        
        # Validate different phone number formats
        if phone_clean.startswith('91') and len(phone_clean) == 12:
            # Indian number with country code: +91XXXXXXXXXX
            return f"+{phone_clean}"
        elif len(phone_clean) == 10:
            # Local Indian number: +91XXXXXXXXXX (assume India)
            return f"+91{phone_clean}"
        elif len(phone_clean) >= 11 and len(phone_clean) <= 15:
            # International number: +XXXXXXXXXXXXX
            return f"+{phone_clean}"
        else:
            raise ValueError('Invalid phone number format. Expected: +[country code][number]')

    class Config:
        schema_extra = {
            "example": {
                "name": "John Doe",
                "email": "john.doe@example.com",
                "password": "password123",
                "phone_number": "1234567890"
            }
        }

class UserLogin(BaseModel):
    email: str = Field(..., min_length=10, max_length=100, description="Email must be a valid email address")
    password: str = Field(..., min_length=8, max_length=100, description="Password must be at least 8 characters long")

    @validator('email')
    def validate_email(cls, v):
        if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', v):
            raise ValueError('Invalid email address')
        return v.strip()
    
    @validator('password')
    def validate_password(cls, v):
        if not re.match(r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{8,}$', v):
            raise ValueError('Password must contain at least 8 characters, one uppercase letter, one lowercase letter, one number, and one special character')
        return v.strip()

    class Config:
        schema_extra = {
            "example": {
                "email": "john.doe@example.com",
                "password": "password123"
            }
        }

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: int
    expires_in_minutes: int

    class Config:
        schema_extra = {
            "example": {
                "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "token_type": "bearer",
                "user_id": 1,
                "expires_in_minutes": 30
            }
        }

class TokenData(BaseModel):
    user_id: Optional[int] = None

class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    phone_number: str
    is_active: bool
    created_at: datetime

    class Config:
        schema_extra = {
            "example": {
                "id": 1,
                "name": "John Doe",
                "email": "john.doe@example.com",
                "phone_number": "+911234567890",
                "is_active": True,
                "created_at": "2024-01-01T00:00:00"
            }
        }