"""
Domain Entities for Project Celestial
Hand tracking and gesture recognition entities.
"""

from dataclasses import dataclass, field
from typing import List, Optional
from .enums import GestureMode


@dataclass
class Coordinates:
    """3D koordinat değer nesnesi (Value Object)"""
    x: float
    y: float
    z: float = 0.0
    
    def to_dict(self) -> dict:
        return {"x": self.x, "y": self.y, "z": self.z}


@dataclass
class Landmark:
    """Tek bir el landmark noktası"""
    id: int
    coordinates: Coordinates
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            **self.coordinates.to_dict()
        }


@dataclass
class HandLandmarks:
    """
    MediaPipe'dan gelen 21 landmark noktası.
    
    Önemli noktalar:
    - 0: Bilek (WRIST)
    - 4: Başparmak ucu
    - 8: İşaret parmağı ucu
    - 12: Orta parmak ucu
    - 16: Yüzük parmağı ucu
    - 20: Serçe parmağı ucu
    """
    landmarks: List[Landmark] = field(default_factory=list)
    
    @property
    def wrist(self) -> Optional[Coordinates]:
        """Bilek koordinatları"""
        if len(self.landmarks) > 0:
            return self.landmarks[0].coordinates
        return None
    
    @property
    def index_tip(self) -> Optional[Coordinates]:
        """İşaret parmağı ucu"""
        if len(self.landmarks) > 8:
            return self.landmarks[8].coordinates
        return None
    
    @property
    def palm_center(self) -> Optional[Coordinates]:
        """Avuç içi merkezi (landmark 0 ve 9 arası)"""
        if len(self.landmarks) > 9:
            wrist = self.landmarks[0].coordinates
            middle_base = self.landmarks[9].coordinates
            return Coordinates(
                x=(wrist.x + middle_base.x) / 2,
                y=(wrist.y + middle_base.y) / 2,
                z=(wrist.z + middle_base.z) / 2
            )
        return None
    
    def get_fingertips(self) -> List[Coordinates]:
        """Tüm parmak uçlarını döndür (4, 8, 12, 16, 20)"""
        tip_indices = [4, 8, 12, 16, 20]
        tips = []
        for idx in tip_indices:
            if len(self.landmarks) > idx:
                tips.append(self.landmarks[idx].coordinates)
        return tips
    
    def to_dict(self) -> dict:
        return {
            "landmarks": [lm.to_dict() for lm in self.landmarks]
        }


@dataclass
class HandState:
    """
    Mevcut el durumunu temsil eden ana entity.
    Frontend'e gönderilecek tüm bilgileri içerir.
    """
    landmarks: Optional[HandLandmarks] = None
    gesture_mode: GestureMode = GestureMode.IDLE
    target_point: Optional[Coordinates] = None
    compactness: float = 0.0  # Elin sıkılık değeri (0-1)
    finger_count: int = 0     # Açık parmak sayısı (0-5)
    is_detected: bool = False
    
    def to_dict(self) -> dict:
        return {
            "is_detected": self.is_detected,
            "gesture_mode": self.gesture_mode.value,
            "target_point": self.target_point.to_dict() if self.target_point else None,
            "compactness": self.compactness,
            "finger_count": self.finger_count,
            "landmarks": self.landmarks.to_dict() if self.landmarks else None
        }

