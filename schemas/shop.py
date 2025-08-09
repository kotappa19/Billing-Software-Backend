from pydantic import BaseModel, Field, validator
import re
from typing import Optional

class ShopCreate(BaseModel):
    name: str = Field(
        ..., 
        min_length=1, 
        max_length=100,
        description="Shop name (1-100 characters)"
    )
    address: str = Field(
        ..., 
        min_length=5, 
        max_length=500,
        description="Shop address (5-500 characters)"
    )
    gst_number: str = Field(
        ..., 
        min_length=15, 
        max_length=15,
        description="GST number (15 characters)"
    )
    phone_number: str = Field(
        ..., 
        min_length=11, 
        max_length=16,
        description="Phone number starting with + followed by country code and number (e.g., +919876543210)"
    )
    user_id: Optional[int] = Field(
        None,
        description="User ID who owns this shop (set automatically during creation)"
    )

    @validator('name')
    def validate_name(cls, v):
        if not v.strip():
            raise ValueError('Shop name cannot be empty or contain only whitespace')
        if not re.match(r'^[a-zA-Z0-9\s\-_\.]+$', v):
            raise ValueError('Shop name can only contain letters, numbers, spaces, hyphens, underscores, and dots')
        return v.strip()

    @validator('address')
    def validate_address(cls, v):
        if not v.strip():
            raise ValueError('Address cannot be empty or contain only whitespace')
        if len(v.strip()) < 5:
            raise ValueError('Address must be at least 5 characters long')
        return v.strip()

    @validator('gst_number')
    def validate_gst_number(cls, v):
        if not v.strip():
            raise ValueError('GST number cannot be empty')
        
        # Remove any spaces or special characters
        gst_clean = re.sub(r'[^0-9A-Z]', '', v.upper())
        
        if len(gst_clean) != 15:
            raise ValueError('GST number must be exactly 15 characters')
        
        # GST number format: 2 digits (state code) + 10 digits (PAN) + 1 digit (entity) + 1 digit (check sum) + 1 digit (Z)
        if not re.match(r'^[0-9]{2}[0-9A-Z]{10}[0-9A-Z]{1}[0-9A-Z]{1}[Z]{1}$', gst_clean):
            raise ValueError('Invalid GST number format. Expected format: 2 digits + 10 alphanumeric + 1 alphanumeric + 1 alphanumeric + Z')
        
        return gst_clean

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
                "name": "ABC Electronics Store",
                "address": "123 Main Street, City Center, Bangalore - 560001",
                "gst_number": "29ABCDE1234F1Z5",
                "phone_number": "+919876543210"
            }
        }

class ShopDelete(BaseModel):
    is_active: bool = Field(
        default=False,
        description="Set to False to deactivate the shop (soft delete)"
    )

    class Config:
        schema_extra = {
            "example": {
                "is_active": False
            }
        }
