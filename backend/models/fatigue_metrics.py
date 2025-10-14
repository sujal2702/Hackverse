from datetime import datetime
from sqlalchemy import Column, Integer, Float, DateTime, ForeignKey, String, Boolean, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from core.database import Base
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

class FatigueMetrics(Base):
    __tablename__ = "fatigue_metrics"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("sessions.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    
    # Fatigue indicators
    fatigue_score = Column(Float, nullable=False)  # 0-100 scale
    fatigue_level = Column(String(20), nullable=False)  # low, medium, high
    
    # PERCLOS (Percentage of Eyelid Closure)
    perclos = Column(Float, nullable=True)  # Percentage of time eyes are closed
    
    # Eye closure metrics
    eye_closure_duration = Column(Float, nullable=True)  # in seconds
    eye_closure_frequency = Column(Float, nullable=True)  # closures per minute
    
    # Head movement metrics
    head_movement_intensity = Column(Float, nullable=True)  # 0-100 scale
    head_movement_frequency = Column(Float, nullable=True)  # movements per minute
    
    # Yawn detection
    yawn_detected = Column(Boolean, default=False)
    yawn_duration = Column(Float, nullable=True)  # in seconds
    yawn_frequency = Column(Float, nullable=True)  # yawns per hour
    
    # Additional metrics
    eye_rubbing = Column(Boolean, default=False)
    eye_rubbing_frequency = Column(Float, nullable=True)  # rubs per hour
    
    # Self-reported metrics
    self_reported_fatigue = Column(Integer, nullable=True)  # 1-10 scale
    self_reported_alertness = Column(Integer, nullable=True)  # 1-10 scale
    
    # Metadata
    metadata = Column(JSON, nullable=True)  # Additional fatigue-related data

    # Relationships
    session = relationship("Session", back_populates="fatigue_metrics")
    user = relationship("User", back_populates="fatigue_metrics")

    def __repr__(self):
        return f"<FatigueMetrics {self.id} - Session {self.session_id}>"

# Pydantic models for API
class FatigueMetricsBase(BaseModel):
    session_id: int
    fatigue_score: float = Field(..., ge=0, le=100)
    fatigue_level: str = Field(..., pattern="^(low|medium|high)$")
    perclos: Optional[float] = Field(None, ge=0, le=100)
    eye_closure_duration: Optional[float] = Field(None, ge=0)
    eye_closure_frequency: Optional[float] = Field(None, ge=0)
    head_movement_intensity: Optional[float] = Field(None, ge=0, le=100)
    head_movement_frequency: Optional[float] = Field(None, ge=0)
    yawn_detected: bool = False
    yawn_duration: Optional[float] = Field(None, ge=0)
    yawn_frequency: Optional[float] = Field(None, ge=0)
    eye_rubbing: bool = False
    eye_rubbing_frequency: Optional[float] = Field(None, ge=0)
    self_reported_fatigue: Optional[int] = Field(None, ge=1, le=10)
    self_reported_alertness: Optional[int] = Field(None, ge=1, le=10)
    metadata: Optional[Dict[str, Any]] = None

class FatigueMetricsCreate(FatigueMetricsBase):
    pass

class FatigueMetricsUpdate(BaseModel):
    fatigue_score: Optional[float] = Field(None, ge=0, le=100)
    fatigue_level: Optional[str] = Field(None, pattern="^(low|medium|high)$")
    perclos: Optional[float] = Field(None, ge=0, le=100)
    eye_closure_duration: Optional[float] = Field(None, ge=0)
    eye_closure_frequency: Optional[float] = Field(None, ge=0)
    head_movement_intensity: Optional[float] = Field(None, ge=0, le=100)
    head_movement_frequency: Optional[float] = Field(None, ge=0)
    yawn_detected: Optional[bool] = None
    yawn_duration: Optional[float] = Field(None, ge=0)
    yawn_frequency: Optional[float] = Field(None, ge=0)
    eye_rubbing: Optional[bool] = None
    eye_rubbing_frequency: Optional[float] = Field(None, ge=0)
    self_reported_fatigue: Optional[int] = Field(None, ge=1, le=10)
    self_reported_alertness: Optional[int] = Field(None, ge=1, le=10)
    metadata: Optional[Dict[str, Any]] = None

class FatigueMetricsInDB(FatigueMetricsBase):
    id: int
    user_id: int
    timestamp: datetime

    class Config:
        from_attributes = True

class FatigueSummary(BaseModel):
    avg_fatigue_score: float = 0.0
    fatigue_distribution: Dict[str, float] = {"low": 0, "medium": 0, "high": 0}
    avg_perclos: Optional[float] = None
    avg_eye_closure_frequency: Optional[float] = None
    avg_yawn_frequency: Optional[float] = None
    time_series: Optional[List[Dict[str, Any]]] = None  # For charts and graphs
    recommendations: List[str] = []  # Fatigue reduction recommendations
