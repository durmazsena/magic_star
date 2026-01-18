"""
Gesture Analysis Use Case
Uses MediaPipe finger count for AKIS mode, Groq for other modes.
"""

import asyncio
from typing import Optional

import sys
sys.path.insert(0, '..')
from domain.entities import HandState, Coordinates
from domain.enums import GestureMode
from domain.protocols import IVisionAnalyzer
from application.state_detector import StateChangeDetector


class GestureAnalysisUseCase:
    """
    El hareketi analiz use case'i.
    AKIS: 1 parmak + konum değişimi → doğrudan aktif
    Diğer modlar: Groq Vision ile belirlenir
    """
    
    # Konum değişim eşiği (normalize koordinatlar 0-1)
    POSITION_THRESHOLD = 0.01  # %1 hareket = AKIS aktif (daha hassas)
    
    def __init__(
        self, 
        vision_analyzer: IVisionAnalyzer,
        state_detector: StateChangeDetector
    ):
        self.vision_analyzer = vision_analyzer
        self.state_detector = state_detector
        self._current_mode: GestureMode = GestureMode.IDLE
        self._is_analyzing: bool = False
        self._lost_frames_count: int = 0
        self._MAX_LOST_FRAMES: int = 30  # ~1 saniye (30fps'te) el kaybında BOSTA'ya geç
        
        # AKIS modu için önceki parmak konumu
        self._prev_finger_pos: Optional[Coordinates] = None
    
    async def execute(self, frame, hand_state: HandState) -> HandState:
        """
        El durumunu analiz et.
        1 parmak + hareket = AKIS (anlık)
        Diğer durumlar = Groq'a gönder
        """
        # El algılanmadıysa - toleranslı bekle
        if not hand_state.is_detected:
            self._lost_frames_count += 1
            
            # 1 saniye bekledikten sonra BOSTA'ya geç
            if self._lost_frames_count > self._MAX_LOST_FRAMES:
                self._current_mode = GestureMode.IDLE
                self.state_detector.update(hand_state)
                self._prev_finger_pos = None
            # else: Tolerans içinde - son modu koru
            
            hand_state.gesture_mode = self._current_mode
            return hand_state
            
        # El algılandı
        self._lost_frames_count = 0
        
        # AKIS modu kontrolü: 1 parmak + hareket
        akis_active = self._check_akis_mode(hand_state)
        
        if akis_active:
            self._current_mode = GestureMode.AKIS
            self.state_detector.update(hand_state)
        else:
            # AKIS değilse (veya AKIS'ten çıktıysa) Groq'u kontrol et
            if self.state_detector.has_changed(hand_state) and not self._is_analyzing:
                self.state_detector.update(hand_state)
                self._is_analyzing = True
                asyncio.create_task(self._analyze_bg(frame))
        
        # Target point'i moda göre ayarla
        hand_state.target_point = self._get_target_for_mode(hand_state)
        hand_state.gesture_mode = self._current_mode
        
        # DEBUG: AKIS modunda koordinatları göster
        if self._current_mode == GestureMode.AKIS and hand_state.target_point:
            print(f"🎯 AKIS target: ({hand_state.target_point.x:.3f}, {hand_state.target_point.y:.3f})")
        
        return hand_state
    
    def _check_akis_mode(self, hand_state: HandState) -> bool:
        """
        AKIS modu kontrolü:
        - İşaret parmağı uzatılmış olmalı (doğrudan kontrol)
        - Parmak konumu belli bir eşiğin üstünde değişmeli
        """
        # Landmark kontrolü
        if hand_state.landmarks is None:
            self._prev_finger_pos = None
            return False
        
        # İşaret parmağı uzatılmış mı? (doğrudan kontrol)
        if not self._is_index_extended(hand_state):
            if self._current_mode == GestureMode.AKIS:
                self._prev_finger_pos = None
                return False
            self._prev_finger_pos = None
            return False
        
        # İşaret parmağı konumunu al
        if hand_state.landmarks.index_tip is None:
            return False
        
        current_pos = hand_state.landmarks.index_tip
        
        # İlk algılama
        if self._prev_finger_pos is None:
            self._prev_finger_pos = current_pos
            return False
        
        # Konum değişimi
        dx = abs(current_pos.x - self._prev_finger_pos.x)
        dy = abs(current_pos.y - self._prev_finger_pos.y)
        distance = (dx**2 + dy**2) ** 0.5
        
        self._prev_finger_pos = current_pos
        
        # Hareket varsa AKIS aktif
        if distance > self.POSITION_THRESHOLD:
            return True
        
        # Zaten AKIS modundaysak devam et
        if self._current_mode == GestureMode.AKIS:
            return True
        
        return False
    
    def _is_index_extended(self, hand_state: HandState) -> bool:
        """
        AKIS için: SADECE işaret parmağı uzatılmış mı?
        Diğer parmaklar (orta, yüzük, serçe) kapalı olmalı.
        """
        if hand_state.landmarks is None or len(hand_state.landmarks.landmarks) < 21:
            return False
        
        landmarks = hand_state.landmarks.landmarks
        
        # İşaret parmağı: tip=8, pip=6
        index_tip = landmarks[8].coordinates
        index_pip = landmarks[6].coordinates
        index_extended = index_tip.y < index_pip.y
        
        if not index_extended:
            return False
        
        # Orta parmak kapalı mı? tip=12, pip=10
        middle_tip = landmarks[12].coordinates
        middle_pip = landmarks[10].coordinates
        middle_extended = middle_tip.y < middle_pip.y
        
        # Yüzük parmak kapalı mı? tip=16, pip=14
        ring_tip = landmarks[16].coordinates
        ring_pip = landmarks[14].coordinates
        ring_extended = ring_tip.y < ring_pip.y
        
        # Serçe parmak kapalı mı? tip=20, pip=18
        pinky_tip = landmarks[20].coordinates
        pinky_pip = landmarks[18].coordinates
        pinky_extended = pinky_tip.y < pinky_pip.y
        
        # AKIS: Sadece işaret parmağı açık, diğerleri kapalı
        other_fingers_closed = not middle_extended and not ring_extended and not pinky_extended
        
        return index_extended and other_fingers_closed

    async def _analyze_bg(self, frame):
        """Background task for Groq analysis"""
        try:
            previous_mode = self._current_mode
            new_mode = await self.vision_analyzer.analyze_gesture(frame)
            
            # Groq hata verirse None döner - modu DEĞİŞTİRME
            if new_mode is None:
                return
            
            if new_mode != GestureMode.IDLE:
                # PATLAMA geçiş algılama
                if previous_mode == GestureMode.GIRDAP and new_mode == GestureMode.SERBEST:
                    self._current_mode = GestureMode.PATLAMA
                else:
                    self._current_mode = new_mode
                    
        except Exception as e:
            print(f"Analysis error: {e}")
        finally:
            self._is_analyzing = False
    
    def _get_target_for_mode(self, state: HandState) -> Optional[Coordinates]:
        """Moda göre target point belirle."""
        if state.landmarks is None:
            return None
        
        mode = self._current_mode
        
        if mode == GestureMode.AKIS:
            return state.landmarks.index_tip
        elif mode == GestureMode.GIRDAP:
            return Coordinates(x=0.5, y=0.5, z=0.0)
        elif mode == GestureMode.IKILI:
            return state.landmarks.palm_center
        else:
            return state.landmarks.palm_center
    
    @property
    def current_mode(self) -> GestureMode:
        return self._current_mode
