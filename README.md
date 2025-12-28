# ⚡ Yapay Zeka Destekli Akıllı Şehir Enerji Yönetim Sistemi

![Project Status](https://img.shields.io/badge/Status-Completed-success)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![Framework](https://img.shields.io/badge/Flask-Backend-green)
![AI](https://img.shields.io/badge/TensorFlow-LSTM-orange)

Bu proje, modern şehirlerin enerji altyapısını dijital ortamda simüle eden, yapay zeka destekli bir **Enerji Yönetim ve Dağıtım Platformu**dur. Sürdürülebilirlik ve enerji verimliliği odaklı geliştirilen sistem, anlık tüketim takibi, kaçak/arıza tespiti ve yenilenebilir enerji öncelikli kaynak yönetimi sağlar.

---

## 📖 İçindekiler
- [Projenin Amacı](#-projenin-amacı)
- [Temel Özellikler](#-temel-özellikler)
- [Teknoloji Yığını](#-teknoloji-yığını)
- [Proje Mimarisi](#-proje-mimarisi)
- [Kurulum ve Çalıştırma](#-kurulum-ve-çalıştırma)
- [Kullanım Senaryoları](#-kullanım-senaryoları)
- [Ekran Görüntüleri](#-ekran-görüntüleri)

---

## 🎯 Projenin Amacı
Artan enerji talebi ve karbon salınımı sorunlarına teknolojik bir çözüm sunmak amacıyla geliştirilen bu sistem;
1.  **Enerji İsrafını Önlemeyi:** Kaçak ve arızaları saniyeler içinde tespit ederek.
2.  **Karbon Ayak İzini Azaltmayı:** Enerji üretiminde Güneş ve Rüzgar gibi yenilenebilir kaynaklara öncelik vererek.
3.  **Otonom Yönetimi:** İnsan müdahalesine gerek kalmadan şebekeyi yöneterek sağlamayı hedefler.

---

## 🌟 Temel Özellikler

### 🧠 1. Yapay Zeka ile Anomali Tespiti (LSTM)
Her binanın geçmiş tüketim verileri **LSTM (Long Short-Term Memory)** derin öğrenme modelleri ile analiz edilir. Beklenen aralığın dışına çıkan ani tüketimler (kaçak veya arıza) anında tespit edilir ve sistemde alarm verilir.

### 🌍 2. Akıllı Şebeke (Smart Grid) Yönetimi
Sistem, şehrin toplam enerji talebini hesaplar ve çevre dostu bir algoritma çalıştırır:
* **Öncelik:** Güneş ☀️ ve Rüzgar 💨
* **Destek:** Jeotermal 🌋 ve Hidroelektrik 💧
* **Son Çare:** Doğalgaz 🔥 ve Kömür ⚫ (Sadece kriz anlarında)

### 🗺️ 3. İnteraktif Şehir Haritası
**Vis.js** tabanlı ağ haritası sayesinde tüm binalar birbirine bağlı düğümler (node) olarak görüntülenir.
* 🟢 **Yeşil:** Normal Tüketim
* 🔴 **Kırmızı:** Anomali / Yüksek Tüketim
* ⚫ **Gri:** Elektrik Kesik

### 🤖 4. IoT Simülasyon Botu
Gerçek dünyadaki akıllı sayaçları taklit eden bir bot, sisteme sürekli olarak anlık veri gönderir. Arıza ve kaçak durumlarını simüle ederek sistemin tepkisini ölçer.

### ✂️ 5. Uzaktan Müdahale (Mesh Network)
Bir binada sorun tespit edildiğinde, **Dijkstra Algoritması** kullanılarak en kısa sinyal rotası hesaplanır ve binanın elektriği uzaktan kesilebilir.

---

## 🛠 Teknoloji Yığını

| Alan | Teknoloji | Kullanım Amacı |
| :--- | :--- | :--- |
| **Backend** | Python, Flask | API Yönetimi ve Sunucu |
| **Yapay Zeka** | TensorFlow, Keras | LSTM Model Eğitimi ve Tahmin |
| **Veri Bilimi** | NumPy, Scikit-learn | Veri İşleme ve Normalizasyon |
| **Frontend** | HTML5, CSS3, JS | Kullanıcı Arayüzü |
| **Görselleştirme** | Vis.js, Chart.js | Ağ Haritası ve Grafikler |
| **Algoritmalar** | NetworkX, Dijkstra | En Kısa Yol ve Ağ Yönetimi |

---

## 📂 Proje Mimarisi

```text
akilli-sehir-projesi/
│
├── api.py                     # Ana Backend Sunucusu (Flask)
├── simulation_bot.py          # IoT Veri Üretim Botu
├── city-location.json         # Şehir Yapılandırma Dosyası
├── city-energy-consumption.json # Veritabanı (JSON)
│
├── ml_training_manager.py # Eğitim Scripti                   
│   
│   
│
├── modules/                   # İş Mantığı Modülleri
│   ├── data_provider.py       # Veri Okuma/Yazma
│   ├── network_manager.py     # Ağ ve Rota Algoritmaları
│   ├── ml_analyzer.py         # AI Tahmin Modülü
│   ├── energy_grid.py         # Enerji Kaynak Yönetimi
│   └── data_generator.py      # Sentetik Veri Üretici
│
└── templates/
    └── index.html             # Frontend Arayüzü
