from pydantic import BaseModel,EmailStr
from typing import Optional
import datetime 

class UserCreate(BaseModel):
    email: EmailStr
    password: str 

class UserLogin(BaseModel):
    email: EmailStr
    password: str 

class UserResponse(BaseModel):
    id: int
    email: EmailStr
    role: str 
    is_verified: bool
    
    class Config:
        from_attributes = True 

class URLCreate(BaseModel):
    original_url: str
    alias: Optional[str] = None
    expiry: Optional[datetime.datetime] = None  
    password: Optional[str] = None 

class URLUpdate(BaseModel):
    original_url: str 
    alias: Optional[str] = None
    expiry: Optional[datetime.datetime] = None
    password: Optional[str] = None 
    ab_variant: Optional[str] = None 

class URLResponse(BaseModel):
    id: int
    short_code: str 
    original_url: str
    alias: Optional[str]
    expiry: Optional[datetime.datetime]
    is_deleted: bool 
    
    class Config:
        from_attributes = True

