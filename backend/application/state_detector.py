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
    Compactness (el sıkılık) değişimine göre tetikler.
    Yüksek eşik = daha az API çağrısı.
    """
    
    def __init__(self, threshold: float = 0.12):  # %12 eşik - dengeli
        self.threshold = threshold
        self._previous_compactness: float = 0.0
        self._previous_detected: bool = False
    
    def has_changed(self, current_state: HandState) -> bool:
        """
        El sıkılığı (compactness) önemli ölçüde değişti mi?
        
        Sadece büyük değişimlerde tetiklenir:
        - Yumruk → Açık el
        - Açık el → Yumruk
        """
        # El algılama durumu değişti
        if current_state.is_detected != self._previous_detected:
            return True
        
        # El algılanmıyorsa değişim yok
        if not current_state.is_detected:
            return False
        
        # Compactness değişimini kontrol et
        change = abs(current_state.compactness - self._previous_compactness)
        
        return change > self.threshold
    
    def update(self, state: HandState) -> None:
        """Önceki durumu güncelle"""
        self._previous_compactness = state.compactness
        self._previous_detected = state.is_detected
    
    def reset(self) -> None:
        """Durumu sıfırla"""
        self._previous_compactness = 0.0
        self._previous_detected = False
