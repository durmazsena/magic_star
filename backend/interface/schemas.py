"""
Pydantic Schemas for API responses
"""

from pydantic import BaseModel
from typing import Optional, List


class CoordinatesSchema(BaseModel):
    """Koordinat şeması"""
    x: float
    y: float
    z: float = 0.0


class LandmarkSchema(BaseModel):
    """Landmark şeması"""
    id: int
    x: float
    y: float
    z: float


class HandDataSchema(BaseModel):
    """WebSocket üzerinden gönderilen el verisi"""
    is_detected: bool
    gesture_mode: str
    target_point: Optional[CoordinatesSchema] = None
    compactness: float = 0.0
    landmarks: Optional[List[LandmarkSchema]] = None


class StatusSchema(BaseModel):
    """API durum yanıtı"""
    status: str
    message: str
