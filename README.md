# 🌌 Project Celestial (Magic Star)

Project Celestial, el hareketlerini kullanarak gerçek zamanlı, estetik bir parçacık simülasyonunu yönetmenizi sağlayan AI destekli bir deneysel projedir. Sistem, düşük gecikmeli el takibi için **MediaPipe**'ı ve karmaşık hareketlerin semantik analizi için **Groq Llama 3.2 Vision** modelini birleştirir.

## 🚀 Özellikler

- **Hibrit Beyin Mimarisi:** 
  - **Refleks (MediaPipe):** El koordinatlarını her karede milisaniyelik hızla takip eder.
  - **Zeka (Groq Vision):** El şeklindeki değişimleri algılayarak parçacıkların fiziksel davranış modunu belirler.
- **Dinamik Fizik Motoru:** Three.js ile tarayıcı tabanlı, akıcı ve yüksek performanslı parçacık simülasyonu.
- **Çeşitli Hareket Modları:**
  - `MOD_AKIS`: Yıldızlar parmağınızı bir yılan gibi takip eder.
  - `MOD_GIRDAP`: Yıldızlar merkeze doğru spiral çizerek çekilir.
  - `MOD_PATLAMA`: Toplanan yıldızlar aniden her yöne dağılır.
  - Ve daha fazlası...

## 🛠️ Teknoloji Yığını

### Backend
- **Python 3.10+**
- **FastAPI:** Yüksek performanslı API ve WebSockets desteği.
- **MediaPipe Hands:** Gerçek zamanlı el iskeleti takibi.
- **Groq SDK:** Llama 3.2 Vision entegrasyonu.
- **OpenCV:** Kamera görüntüsü işleme.

### Frontend
- **Three.js:** 3D parçacık render motoru.
- **Vanilla JavaScript:** Modüler yapı ve performans için.
- **WebSocket:** Backend ile frontend arasında düşük gecikmeli veri transferi.

## 📦 Kurulum ve Çalıştırma

### 1. Hazırlık
Bir Groq API anahtarına ihtiyacınız olacak. `backend/.env` dosyası oluşturun:
```env
GROQ_API_KEY=your_api_key_here
```

### 2. Backend Kurulumu
```bash
cd backend
pip install -r requirements.txt
python main.py
```

### 3. Frontend Kurulumu
Frontend dosyaları statiktir, herhangi bir HTTP sunucusu ile (veya Live Server eklentisi ile) çalıştırılabilir:
```bash
# Örnek:
cd frontend
python3 -m http.server 8000
```

## 🎮 Kullanım
1. Uygulamayı başlattığınızda kameranız açılır.
2. Elinizi kameraya gösterin.
3. Tek parmağınızı kaldırdığınızda `MOD_AKIS` devreye girer.
4. Elinizi yumruk yapıp aniden açtığınızda `MOD_PATLAMA` modunu tetikleyebilirsiniz.
5. Mod değişimleri debug panelinde anlık olarak görüntülenebilir.

---
*Developed with love for generative art and AI.*
