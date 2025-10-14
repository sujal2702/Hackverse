from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Boolean, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from core.database import Base
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

class Session(Base):
    __tablename__ = "sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    start_time = Column(DateTime(timezone=True), server_default=func.now())
    end_time = Column(DateTime(timezone=True), nullable=True)
    duration_seconds = Column(Integer, default=0)  # Duration in seconds
    blink_count = Column(Integer, default=0)
    avg_blink_rate = Column(Float, default=0.0)  # Blinks per minute
    avg_screen_distance = Column(Float, nullable=True)  # Average distance from screen in cm
    posture_score = Column(Float, nullable=True)  # 0-100 score for posture
    fatigue_level = Column(String(50), nullable=True)  # low, medium, high
    notes = Column(String(500), nullable=True)
    metadata = Column(JSON, nullable=True)  # Additional session data

    # Relationships
    user = relationship("User", back_populates="sessions")
    eye_metrics = relationship("EyeMetrics", back_populates="session")
    fatigue_metrics = relationship("FatigueMetrics", back_populates="session")

    def __repr__(self):
        return f"<Session {self.id} - User {self.user_id}>"

# Pydantic models for API
class SessionBase(BaseModel):
    user_id: int
    start_time: datetime
    end_time: Optional[datetime] = None
    duration_seconds: Optional[int] = 0
    blink_count: Optional[int] = 0
    avg_blink_rate: Optional[float] = 0.0
    avg_screen_distance: Optional[float] = None
    posture_score: Optional[float] = None
    fatigue_level: Optional[str] = None
    notes: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None

class SessionCreate(SessionBase):
    pass

class SessionUpdate(BaseModel):
    end_time: Optional[datetime] = None
    duration_seconds: Optional[int] = None
    blink_count: Optional[int] = None
    avg_blink_rate: Optional[float] = None
    avg_screen_distance: Optional[float] = None
    posture_score: Optional[float] = None
    fatigue_level: Optional[str] = None
    notes: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None

class SessionInDB(SessionBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class SessionSummary(BaseModel):
    total_sessions: int = 0
    total_duration_minutes: float = 0.0
    avg_session_duration_minutes: float = 0.0
    avg_blink_rate: float = 0.0
    avg_posture_score: float = 0.0
    fatigue_distribution: Dict[str, int] = {"low": 0, "medium": 0, "high": 0}
    recent_sessions: List[SessionInDB] = []
