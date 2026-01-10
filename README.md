# 🚗 Real-Time Lane Tracking System (Görüntü İşleme Tabanlı Şerit Takibi)

![Python](https://img.shields.io/badge/Python-3.x-blue?style=flat&logo=python)
![OpenCV](https://img.shields.io/badge/OpenCV-4.x-green?style=flat&logo=opencv)
![Status](https://img.shields.io/badge/Status-Completed-success)

> **Proje Sahibi:** Enes Faruk Erkmen (220309007)

Bu proje, otonom sürüş sistemlerinin en temel bileşeni olan **Şerit Takip Sistemi**'ni (Lane Departure Warning System), derin öğrenme modellerine ihtiyaç duymadan, saf görüntü işleme teknikleri ve istatistiksel filtreleme yöntemleri kullanarak gerçekleştirmektedir.

## 🎯 Projenin Amacı ve Problem Tanımı

Otonom araçlarda şerit takibini kararlı (robust) bir şekilde gerçekleştirmek hedeflenmiştir. Geliştirilen algoritma aşağıdaki zorlukları çözmek üzerine kurgulanmıştır:
* **Değişken Işık Koşulları:** Gölgeler ve ani güneş parlamaları.
* **Yol Kusurları:** Kesikli (dashed) şeritlerin algılanması.
* **Video Titremesi:** Kareler arası (frame-by-frame) tutarsızlıklar ve titremeler (flickering).

Proje, standart bir işlemci (CPU) üzerinde gerçek zamanlı çalışacak şekilde optimize edilmiştir.

---

## ⚙️ Algoritma Mimarisi (Pipeline)

Sistem 5 ana aşamadan oluşmaktadır:

### 1. Ön İşleme: RGB -> HLS Dönüşümü
Klasik RGB renk uzayı ışık değişimlerinden çok etkilendiği için **HLS (Hue, Lightness, Saturation)** renk uzayı kullanılmıştır.
* **Beyaz Şeritler:** Yüksek parlaklık (Lightness) değerine göre filtrelenir.
* **Sarı Şeritler:** Işık şiddetinden bağımsız olarak "Renk Özü" (Hue) ile yakalanır.
* **Morfolojik İşlem:** Kesikli şeritleri bütünleştirmek için `Morphological Close` işlemi uygulanır.

<p align="center">
  <img src="assets/mask_hls.png" width="45%" alt="HLS Maskeleme">
</p>

### 2. ROI (Region of Interest) ve Kenar Tespiti
Görüntüdeki gereksiz detaylar (gökyüzü, çevre) işlem yükü oluşturmaması için **Trapezoid (Yamuk)** maske ile filtrelenir. Ardından `Canny` algoritması ile keskin renk geçişleri (gradyanlar) tespit edilir.

<p align="center">
  <img src="assets/roi.png" width="45%" alt="ROI ve Kenar Tespiti">
</p>

### 3. Hough Dönüşümü ve Çizgi Oluşturma
Tespit edilen kenar noktaları `Probabilistic Hough Transform` kullanılarak vektörel doğrulara dönüştürülür. Gürültüyü önlemek için `Min Line Length` ve kesikli şeritleri birleştirmek için `Max Line Gap` parametreleri optimize edilmiştir.

<p align="center">
  <img src="assets/hough.png" width="45%" alt="Hough Çizgileri">
</p>

### 4. Filtreleme ve Konumlandırma
Hough dönüşümünden gelen yüzlerce çizgi arasından anlamlı olanları seçmek için **Robust Fit** algoritması geliştirilmiştir:
* **Eğim Filtresi:** Yatay çizgiler (gölge, köprü vb.) elenir (Slope > 0.35).
* **Ayrıştırma:** Negatif eğimli çizgiler **Sol Şerit**, pozitif eğimli çizgiler **Sağ Şerit** olarak sınıflandırılır.
* **Regresyon:** Seçilen noktalara "En Küçük Kareler Yöntemi" (Least Squares) uygulanarak 1. dereceden doğru oturtulur.

### 5. Stabilizasyon (EMA) ve Hafıza
Video akışındaki titremeleri önlemek ve insan gözüne hitap eden akışkan bir görüntü elde etmek için **LineTracker** sınıfı geliştirilmiştir.
* **EMA (Exponential Moving Average):** Şerit konumu anlık değişmez, geçmiş karelerin ağırlıklı ortalaması alınır.
* **Hafıza (Memory):** Eğer bir karede şerit tespit edilemezse, sistem son başarılı konumu hatırlar.

---

## 📊 Sonuçlar

Sistem; gölgeli yollarda, kesikli şeritlerde ve parlamalarda yüksek başarı oranıyla çalışmaktadır.

<p align="center">
  <img src="assets/result.png" width="80%" alt="Final Sonuç">
</p>

---

## 🚀 Kurulum ve Kullanım

Proje Python ve OpenCV tabanlıdır. Çalıştırmak için:

1.  Gereksinimleri yükleyin:
    ```bash
    pip install opencv-python numpy
    ```
2.  Projeyi klonlayın ve dizine gidin.
3.  Uygulamayı başlatın:
    ```bash
    python main.py
    ```

---

## 🔮 Gelecek Çalışmalar
* Keskin virajlar için 2. derece (parabolik) regresyon eklenmesi.
* Gece sürüşü için dinamik eşik değeri (dynamic thresholding) algoritması.

---
