from sqlalchemy import Column, Integer, String, Float, DateTime
from datetime import datetime
from .database import Base

class Feedback(Base):
    __tablename__ = "feedback"

    id = Column(Integer, primary_key=True, index=True)
    category = Column(String, index=True)
    description = Column(String)
    latitude = Column(Float)
    longitude = Column(Float)
    image_filename = Column(String, nullable=True)
    audio_filename = Column(String, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
