# 🎯 SAM Hover Segmentation

Meta'nın **Segment Anything Model (SAM)** kullanarak, yüklenen bir fotoğraf üzerinde fare ile gezinirken gerçek zamanlı segmentasyon yapan yerel web uygulaması.

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)
![React](https://img.shields.io/badge/React-18-61DAFB?logo=react)
![SAM](https://img.shields.io/badge/Meta-SAM%20ViT--B-purple)

## 🖥️ Nasıl Çalışır?

1. Fotoğraf yüklenir
2. SAM modeli fotoğrafı analiz eder (embedding hesaplar, ~5-15sn CPU)
3. Fare ile fotoğraf üzerinde gezinildiğinde, imlecin altındaki nesne gerçek zamanlı olarak segmente edilir
4. Segmentasyon maskesi yarı saydam renk olarak fotoğrafın üzerine çizilir

## 📦 Kurulum

### 1. Depoyu klonla
```bash
git clone https://github.com/KULLANICI_ADIN/metaSAM.git
cd metaSAM
```

### 2. Backend kurulumu
```bash
cd backend
python -m venv venv

# Windows:
.\venv\Scripts\activate

# Linux/Mac:
source venv/bin/activate

# CPU-only PyTorch (GPU yoksa):
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu

# Diğer bağımlılıklar:
pip install -r requirements.txt
```

### 3. Frontend kurulumu
```bash
cd frontend
npm install
```

## 🚀 Çalıştırma

**Terminal 1 – Backend:**
```bash
cd backend
.\venv\Scripts\python.exe server.py
```
> ⚠️ İlk çalıştırmada SAM modeli (~375MB) otomatik indirilecektir.

**Terminal 2 – Frontend:**
```bash
cd frontend
npm run dev
```

Tarayıcıda **http://localhost:5173** adresine gidin.

## 💾 Disk Alanı

| Bileşen | Boyut |
|---------|-------|
| PyTorch (CPU) | ~150 MB |
| SAM Model (ViT-B) | ~375 MB |
| Diğer bağımlılıklar | ~200 MB |
| Frontend (node_modules) | ~150 MB |
| **Toplam** | **~900 MB** |

## 🛠️ Teknolojiler

- **Backend:** Python, FastAPI, PyTorch, OpenCV, Segment Anything
- **Frontend:** React (Vite), Vanilla CSS
- **Model:** SAM ViT-B (sam_vit_b_01ec64)

## 📝 Lisans

Bu proje eğitim amaçlıdır. SAM modeli Meta'nın Apache 2.0 lisansı altındadır.
