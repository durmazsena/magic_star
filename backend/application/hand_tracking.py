"""
Hand Tracking Use Case
Processes MediaPipe landmarks into usable hand state data.
Now includes finger counting for smart Groq triggering.
"""

from typing import Optional

import sys
sys.path.insert(0, '..')
from domain.entities import HandState, HandLandmarks, Coordinates
from domain.enums import GestureMode
from domain.protocols import IHandTracker


class HandTrackingUseCase:
    """
    El takibi use case'i.
    MediaPipe'dan gelen landmark'ları işler ve HandState oluşturur.
    Parmak sayısını hesaplar.
    """
    
    # MediaPipe parmak ucu ve eklem indeksleri
    FINGER_TIPS = [4, 8, 12, 16, 20]  # Thumb, Index, Middle, Ring, Pinky tips
    FINGER_PIPS = [3, 6, 10, 14, 18]  # PIP joints (orta eklemler)
    FINGER_MCPS = [2, 5, 9, 13, 17]   # MCP joints (taban eklemler)
    
    def __init__(self, tracker: IHandTracker):
        self.tracker = tracker
    
    def execute(self, frame) -> HandState:
        """
        Frame'i işle ve el durumunu döndür.
        """
        landmarks = self.tracker.detect(frame)
        
        if landmarks is None:
            return HandState(
                is_detected=False,
                gesture_mode=GestureMode.IDLE
            )
        
        target = landmarks.palm_center
        compactness = self._calculate_compactness(landmarks)
        
        # Parmak sayısını hesapla
        finger_count = self._count_extended_fingers(landmarks)
        
        return HandState(
            landmarks=landmarks,
            is_detected=True,
            target_point=target,
            compactness=compactness,
            finger_count=finger_count,  # Yeni alan
            gesture_mode=GestureMode.IDLE
        )
    
    def _count_extended_fingers(self, landmarks: HandLandmarks) -> int:
        """
        Açık parmak sayısını hesapla.
        MediaPipe landmark'larını kullanarak her parmağın
        açık mı kapalı mı olduğunu tespit eder.
        
        Returns:
            0-5 arası parmak sayısı
        """
        if len(landmarks.landmarks) < 21:
            return 0
        
        extended_count = 0
        
        # Her parmak için kontrol et
        for i in range(5):
            tip_idx = self.FINGER_TIPS[i]
            pip_idx = self.FINGER_PIPS[i]
            mcp_idx = self.FINGER_MCPS[i]
            
            tip = landmarks.landmarks[tip_idx].coordinates
            pip = landmarks.landmarks[pip_idx].coordinates
            mcp = landmarks.landmarks[mcp_idx].coordinates
            
            if i == 0:  # Başparmak - yatay kontrol
                # Başparmak için x koordinatı kontrolü
                wrist = landmarks.landmarks[0].coordinates
                # Sağ el için: tip.x > pip.x, Sol el için tersi
                # Basit yaklaşım: MCP'ye göre uzaklık
                thumb_extended = abs(tip.x - mcp.x) > 0.05
                if thumb_extended:
                    extended_count += 1
            else:
                # Diğer parmaklar - dikey kontrol
                # Parmak ucu PIP ekleminden yukarıdaysa açık
                # (y koordinatı küçükse yukarıda - MediaPipe koordinat sistemi)
                if tip.y < pip.y:
                    extended_count += 1
        
        return extended_count
    
    def _calculate_compactness(self, landmarks: HandLandmarks) -> float:
        """
        Elin sıkılık değerini hesapla.
        """
        wrist = landmarks.wrist
        fingertips = landmarks.get_fingertips()
        
        if wrist is None or len(fingertips) == 0:
            return 0.0
        
        total_distance = 0.0
        for tip in fingertips:
            distance = (
                (tip.x - wrist.x) ** 2 +
                (tip.y - wrist.y) ** 2 +
                (tip.z - wrist.z) ** 2
            ) ** 0.5
            total_distance += distance
        
        avg_distance = total_distance / len(fingertips)
        return min(avg_distance / 0.3, 1.0)
