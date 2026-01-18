"""
MediaPipe Hand Tracker Implementation
Uses the new MediaPipe Tasks API (v0.10+) - No legacy solutions.
"""

import cv2
import numpy as np
from typing import Optional
import os
import urllib.request

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from domain.entities import HandLandmarks, Landmark, Coordinates
from config.settings import get_settings

# MediaPipe Tasks imports
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision


class MediaPipeTracker:
    """MediaPipe tabanlı el takip sistemi (Tasks API v0.10+)"""
    
    MODEL_URL = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
    
    def __init__(self):
        settings = get_settings()
        
        # Model dosyası yolu
        model_path = os.path.join(
            os.path.dirname(__file__), 
            "hand_landmarker.task"
        )
        
        # Model yoksa indir
        if not os.path.exists(model_path):
            self._download_model(model_path)
        
        # Hand Landmarker oluştur
        base_options = python.BaseOptions(model_asset_path=model_path)
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.IMAGE,
            num_hands=1,
            min_hand_detection_confidence=settings.mediapipe_min_detection_confidence,
            min_tracking_confidence=settings.mediapipe_min_tracking_confidence
        )
        self.detector = vision.HandLandmarker.create_from_options(options)
        print("✅ MediaPipe Hand Landmarker hazır")
    
    def _download_model(self, path: str):
        """Model dosyasını indir"""
        print("📥 Hand Landmarker modeli indiriliyor...")
        try:
            urllib.request.urlretrieve(self.MODEL_URL, path)
            print("✅ Model indirildi!")
        except Exception as e:
            print(f"❌ Model indirme hatası: {e}")
            raise
    
    def detect(self, frame: np.ndarray) -> Optional[HandLandmarks]:
        """
        Frame'den el landmark'larını çıkar.
        
        Args:
            frame: BGR formatında OpenCV görüntüsü
            
        Returns:
            HandLandmarks veya None (el bulunamadıysa)
        """
        # BGR -> RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # MediaPipe Image formatına çevir
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
        
        # Algılama
        result = self.detector.detect(mp_image)
        
        if not result.hand_landmarks:
            return None
        
        # İlk eli al
        hand_landmarks = result.hand_landmarks[0]
        
        # Landmark'ları dönüştür
        landmarks = []
        for idx, lm in enumerate(hand_landmarks):
            landmarks.append(
                Landmark(
                    id=idx,
                    coordinates=Coordinates(
                        x=lm.x,  # 0-1 normalize
                        y=lm.y,
                        z=lm.z
                    )
                )
            )
        
        return HandLandmarks(landmarks=landmarks)
    
    def draw_landmarks(self, frame: np.ndarray, landmarks: HandLandmarks) -> np.ndarray:
        """
        Frame üzerine landmark'ları çiz (debug için).
        """
        h, w, _ = frame.shape
        
        # Bağlantı çizgileri (el iskeleti)
        connections = [
            # Thumb
            (0, 1), (1, 2), (2, 3), (3, 4),
            # Index
            (0, 5), (5, 6), (6, 7), (7, 8),
            # Middle
            (0, 9), (9, 10), (10, 11), (11, 12),
            # Ring
            (0, 13), (13, 14), (14, 15), (15, 16),
            # Pinky
            (0, 17), (17, 18), (18, 19), (19, 20),
            # Palm
            (5, 9), (9, 13), (13, 17)
        ]
        
        # Bağlantıları çiz
        for start, end in connections:
            if start < len(landmarks.landmarks) and end < len(landmarks.landmarks):
                pt1 = landmarks.landmarks[start].coordinates
                pt2 = landmarks.landmarks[end].coordinates
                cv2.line(
                    frame,
                    (int(pt1.x * w), int(pt1.y * h)),
                    (int(pt2.x * w), int(pt2.y * h)),
                    (0, 255, 0), 2
                )
        
        # Her landmark noktasını çiz
        for lm in landmarks.landmarks:
            x = int(lm.coordinates.x * w)
            y = int(lm.coordinates.y * h)
            cv2.circle(frame, (x, y), 5, (0, 255, 0), -1)
        
        # Parmak uçlarını farklı renkte göster
        tip_indices = [4, 8, 12, 16, 20]
        for idx in tip_indices:
            if idx < len(landmarks.landmarks):
                lm = landmarks.landmarks[idx]
                x = int(lm.coordinates.x * w)
                y = int(lm.coordinates.y * h)
                cv2.circle(frame, (x, y), 8, (255, 0, 255), -1)
        
        # Avuç merkezini göster
        palm = landmarks.palm_center
        if palm:
            x = int(palm.x * w)
            y = int(palm.y * h)
            cv2.circle(frame, (x, y), 10, (0, 255, 255), 2)
        
        return frame
    
    def close(self) -> None:
        """Kaynakları serbest bırak"""
        if hasattr(self, 'detector') and self.detector:
            self.detector.close()


# Test kodu
if __name__ == "__main__":
    from infrastructure.camera import OpenCVCamera
    
    print("🖐️ MediaPipe el takip testi başlıyor...")
    
    camera = OpenCVCamera()
    tracker = MediaPipeTracker()
    
    if not camera.open():
        print("❌ Kamera açılamadı!")
        exit(1)
    
    print("✅ Kamera ve MediaPipe hazır. Çıkmak için 'q' tuşuna basın.")
    
    while True:
        frame = camera.read_frame()
        
        if frame is None:
            continue
        
        # El algıla
        landmarks = tracker.detect(frame)
        
        if landmarks:
            # Landmark'ları çiz
            frame = tracker.draw_landmarks(frame, landmarks)
            
            # Bilgi göster
            palm = landmarks.palm_center
            if palm:
                cv2.putText(
                    frame, 
                    f"Palm: ({palm.x:.2f}, {palm.y:.2f})", 
                    (10, 30), 
                    cv2.FONT_HERSHEY_SIMPLEX, 
                    1, 
                    (0, 255, 0), 
                    2
                )
        else:
            cv2.putText(
                frame, 
                "No hand detected", 
                (10, 30), 
                cv2.FONT_HERSHEY_SIMPLEX, 
                1, 
                (0, 0, 255), 
                2
            )
        
        cv2.imshow("MediaPipe Hand Tracking - Press 'q' to quit", frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    tracker.close()
    camera.release()
    cv2.destroyAllWindows()
    print("✅ El takip testi tamamlandı.")
