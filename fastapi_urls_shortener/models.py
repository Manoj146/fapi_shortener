from .database import Base
from sqlalchemy import Column,Integer,String,Boolean,ForeignKey,DateTime
from sqlalchemy.orm import relationship
import datetime

class User(Base):
    __tablename__ = "users"
    id = Column(Integer,primary_key=True,index=True)
    email = Column(String,unique=True,index=True)
    password = Column(String) 
    role = Column(String, default="user")
    is_verified = Column(Boolean, default= False)

    urls = relationship("URL",back_populates="owner",cascade="all, delete")

class URL(Base):
    __tablename__ = "urls"
    id = Column(Integer,primary_key=True,index=True)
    original_url = Column(String)
    short_code = Column(String,unique=True,index=True)
    alias = Column(String,nullable=True)
    expiry = Column(DateTime,nullable=True)
    password = Column(String, nullable=True)
    is_deleted = Column(Boolean, default=False)
    ab_variant = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


    owner_id = Column(Integer, ForeignKey("users.id"))

    owner = relationship("User",back_populates="urls")

