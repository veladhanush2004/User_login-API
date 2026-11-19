import logging
from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean
from sqlalchemy.orm import declarative_base as DeclarativeBase
from sqlalchemy.sql import func

logger = logging.getLogger(__name__)

class User(DeclarativeBase):
    __tablename__ = 'users'
    
    user_id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), nullable = False, unique = True)
    email = Column(Text, nullable = False, unique = True)
    password = Column(String(255), nullable = False)
    phone_number = Column(String(20), nullable = False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    is_active = Column(Boolean, default=True)