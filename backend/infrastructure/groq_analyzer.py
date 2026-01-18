"""
Groq Vision Analyzer Implementation
Uses Groq's Llama Vision model for gesture recognition.
"""

import base64
import cv2
import httpx
import numpy as np
from typing import Optional

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from domain.enums import GestureMode
from config.settings import get_settings


class GroqVisionAnalyzer:
    """Groq Llama Vision tabanlı el hareketi analizi"""
    
    GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
    
    # Llama 4 Scout - aktif vision modeli
    MODEL_NAME = "meta-llama/llama-4-scout-17b-16e-instruct"
    
    # Desteklenen modlar
    VALID_MODES = {
        "MOD_AKIS": GestureMode.AKIS,
        "MOD_SERBEST": GestureMode.SERBEST,
        "MOD_GIRDAP": GestureMode.GIRDAP,
        "MOD_IKILI": GestureMode.IKILI,
        "MOD_UCLU": GestureMode.UCLU,
        "MOD_DORTLU": GestureMode.DORTLU,
        "MOD_PATLAMA": GestureMode.PATLAMA,
        "MOD_BOSTA": GestureMode.IDLE
    }
    
    USER_PROMPT = """Analyze the hand gesture.

STEP 1 - COUNT EXTENDED FINGERS:
- Count ONLY fingers that are FULLY EXTENDED (straight, not bent)
- Thumb counts only if it's clearly pointing outward
- Curled/bent fingers = NOT COUNTED
- Fingers in a fist position = NOT COUNTED

STEP 2 - CLASSIFY:
- 0 fingers extended (fist) -> MOD_GIRDAP
- Just 2 fingers extended (V sign) -> MOD_IKILI
- Just 3 fingers extended -> MOD_UCLU
- Just 4 fingers extended -> MOD_DORTLU
- 5 fingers extended (open hand) -> MOD_SERBEST

If unsure, pick the closest match.

CRITICAL: Respond with ONLY the code (e.g. MOD_GIRDAP). 
DO NOT write explanations, steps, or anything else. JUST the code."""

    def __init__(self):
        settings = get_settings()
        self.api_key = settings.groq_api_key
        self._client: Optional[httpx.AsyncClient] = None
        
        if not self.api_key:
            print("⚠️ GROQ_API_KEY tanımlı değil!")
        else:
            print("✅ Groq Vision Analyzer hazır")
    
    async def _get_client(self) -> httpx.AsyncClient:
        """Lazy client initialization"""
        if self._client is None:
            self._client = httpx.AsyncClient(timeout=30.0)
        return self._client
    
    def _encode_frame(self, frame: np.ndarray) -> str:
        """Frame'i base64'e encode et - daha yüksek kalite"""
        h, w = frame.shape[:2]
        # Daha büyük boyut - daha iyi algılama
        if w > 640:
            scale = 640 / w
            frame = cv2.resize(frame, (640, int(h * scale)))
        
        # Daha yüksek JPEG kalitesi
        _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 90])
        return base64.b64encode(buffer).decode('utf-8')
    
    async def analyze_gesture(self, frame: np.ndarray) -> GestureMode:
        """
        Görüntüdeki el hareketini analiz et.
        
        Args:
            frame: BGR formatında OpenCV görüntüsü
            
        Returns:
            Algılanan GestureMode
        """
        if not self.api_key:
            return GestureMode.IDLE
        
        try:
            client = await self._get_client()
            base64_image = self._encode_frame(frame)
            
            response = await client.post(
                self.GROQ_API_URL,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": self.MODEL_NAME,
                    "messages": [
                        {
                            "role": "user",
                            "content": [
                                {
                                    "type": "text",
                                    "text": self.USER_PROMPT
                                },
                                {
                                    "type": "image_url",
                                    "image_url": {
                                        "url": f"data:image/jpeg;base64,{base64_image}"
                                    }
                                }
                            ]
                        }
                    ],
                    "max_tokens": 20,
                    "temperature": 0.1
                }
            )
            
            response.raise_for_status()
            result = response.json()
            
            # Yanıtı parse et
            content = result["choices"][0]["message"]["content"].strip().upper()
            print(f"🔮 Groq yanıtı: {content}")
            
            # Mod eşleştir
            for mode_str, mode_enum in self.VALID_MODES.items():
                if mode_str in content:
                    return mode_enum
            
            return GestureMode.IDLE
            
        except httpx.HTTPStatusError as e:
            print(f"❌ Groq API hatası: {e.response.status_code} - {e.response.text[:200]}")
            return None  # Hata durumunda modu değiştirme
        except httpx.HTTPError as e:
            print(f"❌ HTTP hatası: {e}")
            return None
        except Exception as e:
            print(f"❌ Beklenmeyen hata: {e}")
            return None
    
    async def close(self) -> None:
        """Kaynakları serbest bırak"""
        if self._client is not None:
            await self._client.aclose()
            self._client = None


# Test kodu
if __name__ == "__main__":
    import asyncio
    
    # Doğrudan import için path ayarla
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from camera import OpenCVCamera
    
    async def test_groq():
        print("🔮 Groq Vision testi başlıyor...")
        
        camera = OpenCVCamera()
        analyzer = GroqVisionAnalyzer()
        
        if not camera.open():
            print("❌ Kamera açılamadı!")
            return
        
        print("✅ Kamera açıldı. Elinizi gösterin, 's' tuşuna basarak analiz edin, 'q' ile çıkın.")
        
        while True:
            frame = camera.read_frame()
            
            if frame is None:
                continue
            
            cv2.imshow("Groq Vision Test - 's' to analyze, 'q' to quit", frame)
            
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord('s'):
                print("🔄 Analiz ediliyor...")
                mode = await analyzer.analyze_gesture(frame)
                print(f"✅ Algılanan mod: {mode.value}")
            elif key == ord('q'):
                break
        
        await analyzer.close()
        camera.release()
        cv2.destroyAllWindows()
        print("✅ Groq Vision testi tamamlandı.")
    
    asyncio.run(test_groq())
