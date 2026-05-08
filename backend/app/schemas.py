from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional

# --- User schemas ---
class UserCreate(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: int
    email: str
    created_at: datetime

    class Config:
        from_attributes = True

# --- Auth schemas ---
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None

# --- Rate schemas ---
class RateResponse(BaseModel):
    pair: str
    rate: float
    timestamp: datetime

    class Config:
        from_attributes = True

# --- Alert schemas ---
class AlertCreate(BaseModel):
    pair: str
    target_rate: float
    direction: str  # "above" or "below"

class AlertResponse(BaseModel):
    id: int
    pair: str
    target_rate: float
    direction: str
    triggered: bool
    created_at: datetime

    class Config:
        from_attributes = True