import os
import io
import time
import base64
import requests as http_requests
import uvicorn
import cv2
import numpy as np
import torch
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from segment_anything import sam_model_registry, SamPredictor

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MODEL_URL = "https://dl.fbaipublicfiles.com/segment_anything/sam_vit_b_01ec64.pth"
MODEL_PATH = os.path.join(os.path.dirname(__file__), "sam_vit_b_01ec64.pth")
MODEL_TYPE = "vit_b"

predictor = None
current_image = None
image_ready = False


class PredictRequest(BaseModel):
    x: float
    y: float
    img_w: float
    img_h: float


def download_model():
    if not os.path.exists(MODEL_PATH):
        print(f"[INFO] Model indiriliyor: {MODEL_PATH} (~375 MB)")
        r = http_requests.get(MODEL_URL, stream=True)
        total = int(r.headers.get("content-length", 0))
        downloaded = 0
        with open(MODEL_PATH, "wb") as f:
            for chunk in r.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
                    downloaded += len(chunk)
                    pct = int(downloaded / total * 100) if total else 0
                    print(f"\r[DOWNLOAD] %{pct}", end="", flush=True)
        print("\n[INFO] Model başarıyla indirildi!")


@app.on_event("startup")
async def startup():
    global predictor
    download_model()
    print("[INFO] SAM modeli yükleniyor...")
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"[INFO] Cihaz: {device}")
    sam = sam_model_registry[MODEL_TYPE](checkpoint=MODEL_PATH)
    sam.to(device=device)
    predictor = SamPredictor(sam)
    print("[INFO] SAM modeli hazır!")


@app.post("/api/upload")
async def upload_image(file: UploadFile = File(...)):
    global current_image, image_ready
    image_ready = False

    contents = await file.read()
    nparr = np.frombuffer(contents, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    if img is None:
        raise HTTPException(400, "Geçersiz resim dosyası")

    current_image = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    h, w = current_image.shape[:2]
    print(f"[INFO] Resim yüklendi: {w}x{h}")

    t0 = time.time()
    predictor.set_image(current_image)
    print(f"[INFO] Embedding hesaplandı ({time.time()-t0:.1f}s)")
    image_ready = True

    return {"status": "success", "width": w, "height": h}


@app.post("/api/predict")
async def predict(req: PredictRequest):
    """
    Frontend, resmin GERÇEK piksel koordinatlarını gönderir.
    img_w, img_h = resmin orijinal boyutları (upload'dan dönen değerler).
    x, y = farenin konumu, frontend tarafında orijinal boyuta çevrilmiş.
    """
    if not image_ready or current_image is None:
        raise HTTPException(400, "Resim henüz hazır değil")

    h, w = current_image.shape[:2]
    px = int(req.x)
    py = int(req.y)
    px = max(0, min(px, w - 1))
    py = max(0, min(py, h - 1))

    input_point = np.array([[px, py]])
    input_label = np.array([1])

    masks, scores, _ = predictor.predict(
        point_coords=input_point,
        point_labels=input_label,
        multimask_output=False,
    )

    mask = masks[0]

    # Maske'yi renkli RGBA PNG'ye çevir
    # Segmente edilen alan: yarı saydam pembe/mavi
    overlay = np.zeros((h, w, 4), dtype=np.uint8)
    overlay[mask] = [59, 130, 246, 100]  # Mavi - yarı saydam

    # Kenar çizgisi ekle
    mask_uint8 = (mask * 255).astype(np.uint8)
    contours, _ = cv2.findContours(mask_uint8, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(overlay, contours, -1, (59, 130, 246, 220), 2)

    # PNG olarak encode et
    _, png_buf = cv2.imencode(".png", overlay)
    b64 = base64.b64encode(png_buf.tobytes()).decode("utf-8")

    return {"mask_png": b64}


if __name__ == "__main__":
    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=False)
