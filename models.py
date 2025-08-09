from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship
from sqlalchemy import String, DateTime
from datetime import datetime

class Shop(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    address: str
    gst_number: str = Field(sa_column=String(100))
    phone_number: str = Field(sa_column=String(15))    
    is_active: bool = Field(default=True)
    user_id: Optional[int] = Field(default=None, foreign_key="users.id")
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        sa_column=DateTime(timezone=True),
    )

    # Relationship to User
    user: Optional["Users"] = Relationship(back_populates="shops")

class Users(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    email: str
    password: str
    phone_number: str = Field(sa_column=String(15))
    is_active: bool = Field(default=True)
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        sa_column=DateTime(timezone=True),
    )
    
    # Relationship to Shop (one-to-many)
    shops: List["Shop"] = Relationship(back_populates="user")
