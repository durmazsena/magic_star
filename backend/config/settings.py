"""
Configuration Settings for Project Celestial
Uses Pydantic BaseSettings for environment variable management.
"""

import os
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Uygulama ayarları"""
    
    # Groq API
    groq_api_key: str = ""
    
    # Kamera ayarları
    camera_index: int = 0
    camera_width: int = 640
    camera_height: int = 480
    
    # MediaPipe ayarları
    mediapipe_min_detection_confidence: float = 0.7
    mediapipe_min_tracking_confidence: float = 0.5
    
    # State change detection - düşük eşik = daha hassas
    change_threshold: float = 0.05  # %5 değişim eşiği (daha hassas)
    
    # Server ayarları
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = True
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache
def get_settings() -> Settings:
    """Singleton settings instance"""
    return Settings()
