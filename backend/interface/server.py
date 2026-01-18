"""
FastAPI Server with WebSocket support
Main interface layer for Project Celestial.
Camera opens on WebSocket connect, closes on disconnect.
"""

import asyncio
import cv2
from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
import json

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import get_settings
from infrastructure.camera import OpenCVCamera
from infrastructure.mediapipe_tracker import MediaPipeTracker
from infrastructure.groq_analyzer import GroqVisionAnalyzer
from application.hand_tracking import HandTrackingUseCase
from application.state_detector import StateChangeDetector
from application.gesture_analysis import GestureAnalysisUseCase


# Global instances (tracker ve groq sadece bir kez init)
tracker: Optional[MediaPipeTracker] = None
groq_analyzer: Optional[GroqVisionAnalyzer] = None

# Aktif bağlantı sayacı
active_connections = 0


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    global tracker, groq_analyzer
    
    print("🚀 Project Celestial Backend başlatılıyor...")
    
    # Sadece tracker ve analyzer init (kamera değil)
    tracker = MediaPipeTracker()
    groq_analyzer = GroqVisionAnalyzer()
    
    print("✅ MediaPipe hazır")
    print("✅ Groq Vision hazır")
    print("📷 Kamera: WebSocket bağlantısında açılacak")
    
    yield
    
    # Cleanup
    print("🛑 Kapatılıyor...")
    if tracker:
        tracker.close()
    if groq_analyzer:
        await groq_analyzer.close()
    print("✅ Temizlik tamamlandı")


app = FastAPI(
    title="Project Celestial API",
    description="AI-powered particle control system using hand gestures",
    version="1.0.0",
    lifespan=lifespan
)

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "ok",
        "project": "Project Celestial",
        "message": "El hareketleri ile yıldızları kontrol et 🌌"
    }


@app.get("/status")
async def status():
    """System status"""
    return {
        "active_connections": active_connections,
        "tracker": tracker is not None,
        "groq": groq_analyzer is not None
    }


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    Ana WebSocket endpoint'i.
    Bağlantıda kamera açılır, kapanınca kamera kapanır.
    """
    global active_connections
    
    await websocket.accept()
    print("🔌 WebSocket bağlantısı kuruldu")
    
    # Her bağlantı için ayrı kamera instance
    camera = OpenCVCamera()
    
    if not camera.open():
        await websocket.send_json({
            "error": "Kamera açılamadı",
            "is_detected": False,
            "gesture_mode": "MOD_BOSTA"
        })
        await websocket.close()
        return
    
    print("📷 Kamera açıldı")
    active_connections += 1
    
    # Use case'leri oluştur
    hand_tracking = HandTrackingUseCase(tracker)
    state_detector = StateChangeDetector()
    gesture_analysis = GestureAnalysisUseCase(groq_analyzer, state_detector)
    
    try:
        while True:
            # Frame oku
            frame = camera.read_frame()
            
            if frame is None:
                await asyncio.sleep(0.01)
                continue
            
            # El takibi
            hand_state = hand_tracking.execute(frame)
            
            # Gesture analizi (async)
            hand_state = await gesture_analysis.execute(frame, hand_state)
            
            # Frontend'e gönder
            data = hand_state.to_dict()
            await websocket.send_json(data)
            
            # ~30 FPS
            await asyncio.sleep(0.033)
            
    except WebSocketDisconnect:
        print("🔌 WebSocket bağlantısı kapatıldı")
    except Exception as e:
        print(f"❌ WebSocket hatası: {e}")
    finally:
        # Kamerayı kapat
        camera.release()
        active_connections -= 1
        print("📷 Kamera kapatıldı")


# Debug endpoint - tek frame analizi
@app.get("/debug/capture")
async def debug_capture():
    """Tek frame yakala ve analiz et (debug için)"""
    global tracker, groq_analyzer
    
    # Geçici kamera aç
    camera = OpenCVCamera()
    if not camera.open():
        return {"error": "Kamera açılamadı"}
    
    try:
        frame = camera.read_frame()
        if frame is None:
            return {"error": "Frame okunamadı"}
        
        # El algıla
        landmarks = tracker.detect(frame)
        
        if landmarks is None:
            return {
                "is_detected": False,
                "message": "El algılanmadı"
            }
        
        # Groq'a gönder
        mode = await groq_analyzer.analyze_gesture(frame)
        
        return {
            "is_detected": True,
            "gesture_mode": mode.value,
            "landmark_count": len(landmarks.landmarks),
            "palm_center": landmarks.palm_center.to_dict() if landmarks.palm_center else None
        }
    finally:
        camera.release()
