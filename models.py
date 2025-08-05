from typing import Optional
from sqlmodel import SQLModel, Field
from sqlalchemy import String, DateTime
from datetime import datetime

class Shop(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    address: str
    gst_number: str = Field(sa_column=String(100))
    phone_number: str = Field(sa_column=String(15))    
    is_active: bool = Field(default=True)
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        sa_column=DateTime(timezone=True),
    )
    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        sa_column=DateTime(timezone=True),
    )
