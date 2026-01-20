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
        Açık parmak sayısını hesapla (Mesafe Tabanlı - Küçük El Dostu).
        Parmak ucunun bileğe uzaklığını, eklemin bileğe uzaklığı ile kıyaslar.
        Bu yöntem elin açısı ve boyutu ne olursa olsun daha istikrarlıdır.
        """
        if len(landmarks.landmarks) < 21:
            return 0
        
        extended_count = 0
        wrist = landmarks.landmarks[0].coordinates
        
        # Her parmak için kontrol et
        for i in range(5):
            tip_idx = self.FINGER_TIPS[i]
            mcp_idx = self.FINGER_MCPS[i] # Taban eklem
            
            tip = landmarks.landmarks[tip_idx].coordinates
            mcp = landmarks.landmarks[mcp_idx].coordinates
            
            # Bileğe olan uzaklıkları hesapla
            dist_tip = ((tip.x - wrist.x)**2 + (tip.y - wrist.y)**2)**0.5
            dist_mcp = ((mcp.x - wrist.x)**2 + (mcp.y - wrist.y)**2)**0.5
            
            if i == 0:  # Başparmak
                # Başparmak için MCP ve Tip arası mesafe önemli
                thumb_dist = ((tip.x - mcp.x)**2 + (tip.y - mcp.y)**2)**0.5
                if thumb_dist > 0.06: # Başparmak açıksa MCP'den uzaklaşır
                    extended_count += 1
            else:
                # Diğer parmaklar: Uç, tabandan belirgin şekilde uzaksa açıktır
                if dist_tip > dist_mcp * 1.2: 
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
