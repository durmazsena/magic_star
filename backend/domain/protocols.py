"""
Domain Protocols for Project Celestial
Interface definitions for dependency inversion.
"""

from typing import Protocol, Optional, runtime_checkable
from abc import abstractmethod
import numpy as np

from .entities import HandLandmarks, HandState
from .enums import GestureMode


@runtime_checkable
class ICamera(Protocol):
    """Kamera arayüzü"""
    
    @abstractmethod
    def open(self) -> bool:
        """Kamerayı aç"""
        ...
    
    @abstractmethod
    def read_frame(self) -> Optional[np.ndarray]:
        """Tek frame oku"""
        ...
    
    @abstractmethod
    def release(self) -> None:
        """Kamerayı kapat"""
        ...
    
    @abstractmethod
    def is_opened(self) -> bool:
        """Kamera açık mı?"""
        ...


@runtime_checkable
class IHandTracker(Protocol):
    """El takip arayüzü"""
    
    @abstractmethod
    def detect(self, frame: np.ndarray) -> Optional[HandLandmarks]:
        """
        Frame'den el landmark'larını çıkar.
        
        Args:
            frame: BGR formatında OpenCV görüntüsü
            
        Returns:
            HandLandmarks veya None (el bulunamadıysa)
        """
        ...
    
    @abstractmethod
    def close(self) -> None:
        """Kaynakları serbest bırak"""
        ...


@runtime_checkable
class IVisionAnalyzer(Protocol):
    """Görüntü analiz arayüzü (Groq Vision)"""
    
    @abstractmethod
    async def analyze_gesture(self, frame: np.ndarray) -> GestureMode:
        """
        Görüntüdeki el hareketini analiz et.
        
        Args:
            frame: BGR formatında OpenCV görüntüsü
            
        Returns:
            Algılanan GestureMode
        """
        ...


@runtime_checkable
class IStateChangeDetector(Protocol):
    """Durum değişimi algılama arayüzü"""
    
    @abstractmethod
    def has_changed(self, current_state: HandState) -> bool:
        """
        Elin şekli değişti mi?
        
        Args:
            current_state: Mevcut el durumu
            
        Returns:
            True ise Groq'a gönderilmeli
        """
        ...
    
    @abstractmethod
    def update(self, state: HandState) -> None:
        """Önceki durumu güncelle"""
        ...
