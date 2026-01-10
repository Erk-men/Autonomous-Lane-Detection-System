# Autonomous-Lane-Detection-System

# 🚗 Real-Time Lane Detection System with OpenCV

![Python](https://img.shields.io/badge/Python-3.x-blue.svg)
![OpenCV](https://img.shields.io/badge/OpenCV-4.x-green.svg)
![Status](https://img.shields.io/badge/Status-Completed-success.svg)

**Gelişmiş Görüntü İşleme Teknikleri ile Otonom Şerit Takip Sistemi**

Bu proje, otonom araç teknolojileri için hayati öneme sahip olan şerit takip sistemini (Lane Detection), derin öğrenme modellerine ihtiyaç duymadan, saf görüntü işleme teknikleri ve istatistiksel filtreleme yöntemleri kullanarak gerçek zamanlı olarak gerçekleştirir.

---

## 🎯 Projenin Amacı ve Özellikleri

[cite_start]Bu projenin temel amacı, değişen ışık koşulları ve yol kusurları (kesik şeritler, gölgeler) altında dahi kararlı (robust) çalışan bir algoritma geliştirmektir[cite: 85, 86].

### 🚀 Öne Çıkan Teknik Yetenekler
* [cite_start]**HLS Renk Uzayı Analizi:** RGB'nin ışık hassasiyetinden etkilenmemek için sarı ve beyaz şeritler HLS (Hue, Lightness, Saturation) uzayında filtrelenir[cite: 99, 101].
* [cite_start]**Akıllı Stabilizasyon (EMA):** Video akışındaki titremeleri önlemek için **Üstel Hareketli Ortalama (Exponential Moving Average)** filtresi kullanılır[cite: 91, 124].
* [cite_start]**Hafıza Modülü:** Şeritlerin silik olduğu veya anlık olarak kaybolduğu durumlarda sistem son başarılı konumu hatırlar[cite: 128].
* [cite_start]**Düşük Kaynak Tüketimi:** GPU gerektirmez, tamamen CPU üzerinde optimize edilmiştir[cite: 92].

---

## 🛠️ Kurulum ve Kullanım

Projeyi yerel makinenizde çalıştırmak için aşağıdaki adımları izleyin.

### Gereksinimler
* Python 3.x
* OpenCV (`cv2`)
* NumPy

```bash
pip install opencv-python numpy
