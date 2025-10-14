from datetime import datetime
from sqlalchemy import Column, Integer, Float, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from core.database import Base
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

class EyeMetrics(Base):
    __tablename__ = "eye_metrics"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("sessions.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    
    # Blink metrics
    blink_detected = Column(Boolean, default=False)
    blink_duration = Column(Float, nullable=True)  # in seconds
    blink_interval = Column(Float, nullable=True)  # time since last blink in seconds
    
    # Eye aspect ratio (EAR) metrics
    left_ear = Column(Float, nullable=True)  # Left eye aspect ratio
    right_ear = Column(Float, nullable=True)  # Right eye aspect ratio
    avg_ear = Column(Float, nullable=True)   # Average EAR
    
    # Gaze metrics
    gaze_direction = Column(String(20), nullable=True)  # left, right, center, up, down
    gaze_angle_x = Column(Float, nullable=True)  # Horizontal gaze angle in degrees
    gaze_angle_y = Column(Float, nullable=True)  # Vertical gaze angle in degrees
    
    # Pupil metrics
    left_pupil_diameter = Column(Float, nullable=True)  # in mm
    right_pupil_diameter = Column(Float, nullable=True)  # in mm
    
    # Additional metrics
    screen_distance = Column(Float, nullable=True)  # Estimated distance from screen in cm
    head_pose = Column(JSON, nullable=True)  # Head pose angles (pitch, yaw, roll)
    metadata = Column(JSON, nullable=True)  # Additional metrics data

    # Relationships
    session = relationship("Session", back_populates="eye_metrics")
    user = relationship("User", back_populates="eye_metrics")

    def __repr__(self):
        return f"<EyeMetrics {self.id} - Session {self.session_id}>"

# Pydantic models for API
class EyeMetricsBase(BaseModel):
    session_id: int
    blink_detected: bool = False
    blink_duration: Optional[float] = None
    blink_interval: Optional[float] = None
    left_ear: Optional[float] = None
    right_ear: Optional[float] = None
    avg_ear: Optional[float] = None
    gaze_direction: Optional[str] = None
    gaze_angle_x: Optional[float] = None
    gaze_angle_y: Optional[float] = None
    left_pupil_diameter: Optional[float] = None
    right_pupil_diameter: Optional[float] = None
    screen_distance: Optional[float] = None
    head_pose: Optional[Dict[str, float]] = None
    metadata: Optional[Dict[str, Any]] = None

class EyeMetricsCreate(EyeMetricsBase):
    pass

class EyeMetricsUpdate(BaseModel):
    blink_detected: Optional[bool] = None
    blink_duration: Optional[float] = None
    blink_interval: Optional[float] = None
    left_ear: Optional[float] = None
    right_ear: Optional[float] = None
    avg_ear: Optional[float] = None
    gaze_direction: Optional[str] = None
    gaze_angle_x: Optional[float] = None
    gaze_angle_y: Optional[float] = None
    left_pupil_diameter: Optional[float] = None
    right_pupil_diameter: Optional[float] = None
    screen_distance: Optional[float] = None
    head_pose: Optional[Dict[str, float]] = None
    metadata: Optional[Dict[str, Any]] = None

class EyeMetricsInDB(EyeMetricsBase):
    id: int
    user_id: int
    timestamp: datetime

    class Config:
        from_attributes = True

class EyeMetricsSummary(BaseModel):
    blink_count: int = 0
    avg_blink_rate: float = 0.0  # blinks per minute
    avg_ear: Optional[float] = None
    avg_gaze_angles: Optional[Dict[str, float]] = None
    avg_pupil_diameter: Optional[float] = None
    avg_screen_distance: Optional[float] = None
    time_series: Optional[List[Dict[str, Any]]] = None  # For charts and graphs
