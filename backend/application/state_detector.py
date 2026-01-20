"""
State Change Detector
Original compactness-based detection with HIGH threshold.
"""

import sys
sys.path.insert(0, '..')
from domain.entities import HandState


class StateChangeDetector:
    """
    El durumundaki değişimleri algılar.
    Compactness ve Parmak Sayısı değişimine göre tetikler.
    """
    
    def __init__(self, threshold: float = 0.08):  # %8 eşik - daha hassas
        self.threshold = threshold
        self._previous_compactness: float = 0.0
        self._previous_finger_count: int = 0
        self._previous_detected: bool = False
    
    def has_changed(self, current_state: HandState) -> bool:
        """
        El durumunda önemli bir değişim oldu mu?
        """
        # El algılama durumu değişti
        if current_state.is_detected != self._previous_detected:
            return True
        
        # El algılanmıyorsa değişim yok
        if not current_state.is_detected:
            return False
        
        # 1. Parmak sayısı değişti mi? (En önemli tetikleyici)
        if current_state.finger_count != self._previous_finger_count:
            return True
            
        # 2. Compactness (sıkılık) değişimi
        change = abs(current_state.compactness - self._previous_compactness)
        if change > self.threshold:
            return True
            
        return False
    
    def update(self, state: HandState) -> None:
        """Önceki durumu güncelle"""
        self._previous_compactness = state.compactness
        self._previous_finger_count = state.finger_count
        self._previous_detected = state.is_detected
    
    def reset(self) -> None:
        """Durumu sıfırla"""
        self._previous_compactness = 0.0
        self._previous_detected = False
