<div align="center">

# 🚗 Advanced Lane Detection System
### Robust Real-Time Lane Tracking with Computer Vision

![Python](https://img.shields.io/badge/Python-3.x-blue?style=for-the-badge&logo=python&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-4.x-green?style=for-the-badge&logo=opencv&logoColor=white)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-grey?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)

<p align="center">
  <img src="screenshots/result_preview.png" alt="Lane Detection Result" width="600"/>
</p>

*Otonom sürüş sistemleri için geliştirilmiş; gölgeli yollarda, kesik şeritlerde ve değişken ışık koşullarında çalışan kararlı (robust) şerit takip algoritması.*

[Özellikler](#-key-features) • [Kurulum](#-installation) • [Algoritma](#-algorithm-pipeline) • [İletişim](#-contact)

</div>

---

## 💡 Project Overview (Proje Özeti)

Bu proje, otonom araçların çevresel algılama katmanının en kritik bileşeni olan **Şerit Takip Sistemi**'ni (LDWS) simüle eder. Derin öğrenme modellerinin yüksek işlemci maliyeti yerine, optimize edilmiş **Görüntü İşleme (Image Processing)** teknikleri ve **İstatistiksel Filtreleme** yöntemleri kullanılarak CPU üzerinde gerçek zamanlı (Real-Time) performans hedeflenmiştir.

Klasik yöntemlerin aksine, bu projede kullanılan **HLS Renk Uzayı** ve **EMA (Exponential Moving Average)** filtresi sayesinde titremesiz ve kesintisiz bir sürüş hattı çizilir.

## 🚀 Key Features (Temel Özellikler)

| Özellik | Teknik Detay | Açıklama |
| :--- | :--- | :--- |
| **Gelişmiş Renk Analizi** | `RGB` -> `HLS` | Işık parlamalarından ve gölgelerden etkilenmeden sarı/beyaz şerit ayrımı. |
| **Gürültü Filtreleme** | `Morphological Closing` | Kesik (dashed) şeritleri birleştirir ve asfalttaki lekeleri yok eder. |
| **ROI Odaklanma** | `Trapezoid Masking` | Sadece yol yüzeyine odaklanarak işlemci yükünü %60 azaltır. |
| **Akıllı Çizgi Tespiti** | `Probabilistic Hough` | Kenar noktalarını vektörel doğrulara dönüştürür. |
| **Stabilizasyon** | `EMA Smoothing` | Kareler arası titremeyi önler, insan gözüne uygun akışkan çizim yapar. |
| **Hafıza Modülü** | `State Preservation` | Şerit silikleşse bile sistem son başarılı konumu hatırlar. |

---

## 🛠️ Algorithm Pipeline (Çalışma Mantığı)

Sistem 5 aşamalı bir "Pipeline" üzerinden görüntüleri işler:

### 1. Pre-Processing & Color Thresholding
Görüntü BGR formatından HLS (Hue, Lightness, Saturation) formatına dönüştürülür. Bu sayede asfalt üzerindeki ağaç gölgeleri "siyah şerit" olarak algılanmaz.

<div align="center">
  <img src="screenshots/mask_hls.png" width="45%" alt="HLS Mask"/>
  <img src="screenshots/edges.png" width="45%" alt="Canny Edges"/>
</div>

### 2. Edge Detection & ROI
`Canny` algoritması ile gradyan geçişleri yakalanır ve `Region of Interest (ROI)` maskesi ile gökyüzü/çevre filtrelenir.

### 3. Lane Fitting & Smoothing
Elde edilen ham veriler `cv2.HoughLinesP` ile taranır. **LineTracker** sınıfı, algılanan çizgileri geçmiş karelerle kıyaslar ve `alpha=0.07` katsayısı ile yumuşatarak ekrana çizer.

---

## 💻 Installation & Usage (Kurulum)

Projeyi yerel makinenizde çalıştırmak için aşağıdaki adımları izleyin.

### 1. Repoyu Klonlayın
```bash
git clone [https://github.com/KULLANICI_ADINIZ/Advanced-Lane-Detection.git](https://github.com/KULLANICI_ADINIZ/Advanced-Lane-Detection.git)
cd Advanced-Lane-Detection
