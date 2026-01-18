# 🌌 Project Celestial: AI Destekli Parçacık Kontrol Sistemi

Bu proje, el hareketlerini kullanarak tarayıcı tabanlı, estetik bir parçacık simülasyonunu (yıldızları) yönetmeyi hedefler. Sistem, gerçek zamanlı takip için **MediaPipe** ve karmaşık niyet analizi için **Groq Llama 3.2 Vision** kullanır.

## 1. Mimari Tasarım (Hibrit Beyin)

Sistem iki ana karar mekanizmasından oluşur:

### 🧠 Hızlı Beyin (Refleksler - MediaPipe)
* **Görevi:** Elin X, Y, Z koordinatlarını milisaniyelik hızla takip etmek.
* **Sıklık:** Her karede (30+ FPS).
* **Etkisi:** Parçacıkların çekim merkezini (Gravity Point) belirler.

### 🔮 Bilge Beyin (Karar Verici - Groq Vision)
* **Görevi:** Elin şeklini ve semantik anlamını çözmek (Yumruk mu, 2 parmak mı? Büyü yapıyor mu?).
* **Sıklık:** Sadece el şekli değiştiğinde (**Event-Driven**).
* **Etkisi:** Parçacıkların fizik kurallarını ve davranış modunu (State) değiştirir.

---

## 2. Hareket ve Efekt Haritası (Gesture Mapping)

Kullanıcıdan gelen hareketlere göre parçacıkların davranış senaryoları:

| El Hareketi | Groq Çıktısı | Fizik Davranışı (Three.js) | Görsel Efekt |
| :--- | :--- | :--- | :--- |
| **İşaret Parmağı** | `MOD_AKIS` | **Target:** İşaret parmağı ucu.<br>**Fizik:** Yüksek çekim, düşük saçılma. | **Kuyruklu Yıldız:** Yıldızlar tek bir şerit halinde, yılan gibi parmağı takip eder. Arkada iz bırakır. |
| **Avuç Açık** | `MOD_SERBEST` | **Target:** Avuç içi merkezi.<br>**Fizik:** Düşük çekim, yüksek sürtünme. | **Nebula (Bulutsu):** Yıldızlar elin etrafında dağınık bir bulut gibi süzülür. |
| **Yumruk** | `MOD_GIRDAP` | **Target:** Ekran merkezi.<br>**Fizik:** Merkezcil kuvvet + Dönme (Curl Noise). | **Kara Delik:** Yıldızlar dönerek (spiral çizerek) hızla merkeze çekilir ve sıkışır. |
| **2 Parmak (Zafer)** | `MOD_IKILI` | **Target:** Sol ve Sağ odak noktaları.<br>**Fizik:** Sürü ikiye bölünür. | **Bölünme:** Yıldız sürüsü iki farklı galaksiye ayrılır gibi iki yana açılır. |
| **3 veya 4 Parmak** | `MOD_COKLU` | **Target:** Parmak sayısı kadar odak noktası.<br>**Fizik:** Sürü 3 veya 4 kümeye ayrılır. | **Takımyıldız:** Yıldızlar parmak uçlarına denk gelecek şekilde küçük öbeklere ayrılır. |
| **Yumruktan -> Açığa** | `MOD_PATLAMA` | **Target:** Dışarı doğru itme (Repulsion).<br>**Fizik:** Negatif çekim (İtme). | **Supernova:** Toplanan yıldızlar aniden her yöne hızla patlar ve dağılır. |

---

## 3. Teknoloji Yığını (Tech Stack)

### Backend (Python)
* **OpenCV:** Kamera görüntüsü yakalama.
* **MediaPipe Hands:** İskelet takibi ve "Şekil Değişimi" tetikleyicisi. 
* **Groq SDK:** Llama 3.2 Vision (veya Llama 4 Scout) ile görüntü anlamlandırma.
* **Flask + Flask-SocketIO:** Python verisini tarayıcıya (frontend) canlı aktarma.

### Frontend (JavaScript)
* **Three.js:** 3D render motoru.
* **GPUComputationRenderer (Opsiyonel):** 10.000+ parçacığı kasmadan yönetmek için GPGPU hesaplaması.
* **Socket.io-client:** Python'dan gelen veriyi dinleme.

---

## 4. Geliştirme Adımları (Roadmap)

### Aşama 1: Python Çekirdeği (Backend Logic)
- [ ] Kamerayı aç ve MediaPipe ile el iskeletini çiz.
- [ ] **"Değişim Algoritması"**nı yaz: Elin şekli ne zaman değişti? (Parmak uçlarının bileğe uzaklık değişimi).
- [ ] Değişim anında görüntüyü yakalayıp Groq API'ye gönderen fonksiyonu entegre et.
- [ ] Flask SocketIO sunucusunu kur (Veriyi dışarı açmaya hazırla).

### Aşama 2: Görsel Motor (Frontend - Three.js)
- [ ] Boş bir Three.js sahnesi kur.
- [ ] Parlak, şeffaf bir "Star Texture" (Yıldız dokusu) oluştur.
- [ ] Basit fizik motoru yaz: Yıldızlar mouse'u takip etsin (Test için).
- [ ] Custom Shader ekle: Yıldızların sadece hareket etmesi değil, renklerinin ve parlaklıklarının da değişmesi için.

### Aşama 3: Bağlantı ve Büyü (Integration)
- [ ] Python'dan gelen `(x, y)` verisini Three.js'deki çekim merkezine bağla.
- [ ] Python'dan gelen `MOD_...` bilgisini Three.js'deki fizik kurallarına bağla.
    * *Örnek:* Gelen veri `MOD_GIRDAP` ise, JS tarafında `rotationForce` değişkenini artır.

### Aşama 4: İnce Ayar (Polish)
- [ ] "Süzülme" (Lerp) ayarları: Hareketlerin robotik değil akışkan olması için matematiksel yumuşatma.
- [ ] Bloom (Parlama) Efekti: Post-processing ekleyerek yıldızların neon gibi parlamasını sağla.

---

## 5. Kritik Algoritma: Akıllı Tetikleyici (Pseudo-Code)

Sistemi hızlandıran ve API maliyetini düşüren temel mantık:

```python
def check_state_change(landmarks):
    # Parmak uçlarının bileğe olan mesafesini ölç (Sıkılık hesapla)
    compactness = calculate_compactness(landmarks)
    
    # Eğer önceki kareye göre %15'ten fazla değişim varsa
    if abs(compactness - previous_compactness) > THRESHOLD:
        # Sadece bu anda görüntüyü Groq'a gönder ve yeni modu belirle
        trigger_groq_analysis()
        return True
    
    # Değişim yoksa, sadece koordinatları güncelle (Groq'u yorma)
    return False