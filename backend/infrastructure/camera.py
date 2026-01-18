"""
OpenCV Camera Implementation
Implements ICamera protocol for video capture.
"""

import cv2
import numpy as np
from typing import Optional

import sys
sys.path.insert(0, '..')
from config.settings import get_settings


class OpenCVCamera:
    """OpenCV tabanlı kamera yönetimi"""
    
    def __init__(self, camera_index: Optional[int] = None):
        settings = get_settings()
        self.camera_index = camera_index if camera_index is not None else settings.camera_index
        self.width = settings.camera_width
        self.height = settings.camera_height
        self._cap: Optional[cv2.VideoCapture] = None
    
    def open(self) -> bool:
        """Kamerayı aç"""
        self._cap = cv2.VideoCapture(self.camera_index)
        
        if not self._cap.isOpened():
            return False
        
        # Çözünürlük ayarla
        self._cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
        self._cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
        
        return True
    
    def read_frame(self) -> Optional[np.ndarray]:
        """Tek frame oku (BGR format, yatay ayna)"""
        if self._cap is None or not self._cap.isOpened():
            return None
        
        ret, frame = self._cap.read()
        
        if ret and frame is not None:
            # Yatay ayna efekti (1 = horizontal flip)
            frame = cv2.flip(frame, 1)
        
        return frame if ret else None
    
    def release(self) -> None:
        """Kamerayı kapat"""
        if self._cap is not None:
            self._cap.release()
            self._cap = None
    
    def is_opened(self) -> bool:
        """Kamera açık mı?"""
        return self._cap is not None and self._cap.isOpened()


# Test kodu
if __name__ == "__main__":
    print("🎥 Kamera testi başlıyor...")
    
    camera = OpenCVCamera()
    
    if not camera.open():
        print("❌ Kamera açılamadı!")
        exit(1)
    
    print("✅ Kamera açıldı. Çıkmak için 'q' tuşuna basın.")
    
    while True:
        frame = camera.read_frame()
        
        if frame is None:
            print("❌ Frame okunamadı!")
            break
        
        cv2.imshow("Camera Test - Press 'q' to quit", frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    camera.release()
    cv2.destroyAllWindows()
    print("✅ Kamera testi tamamlandı.")
