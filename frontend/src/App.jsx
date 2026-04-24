import { useState, useRef, useCallback } from 'react';
import axios from 'axios';
import './index.css';

function App() {
  const [imagePreview, setImagePreview] = useState(null);
  const [status, setStatus] = useState('idle');
  const [maskSrc, setMaskSrc] = useState(null);
  const [realSize, setRealSize] = useState({ w: 0, h: 0 });
  const imgRef = useRef(null);
  const timerRef = useRef(null);

  const handleFileChange = (e) => {
    const file = e.target.files[0];
    if (!file) return;
    setImagePreview(URL.createObjectURL(file));
    setMaskSrc(null);
    uploadImage(file);
  };

  const uploadImage = async (file) => {
    setStatus('processing');
    const formData = new FormData();
    formData.append('file', file);
    try {
      const res = await axios.post('http://localhost:8000/api/upload', formData);
      if (res.data.status === 'success') {
        setRealSize({ w: res.data.width, h: res.data.height });
        setStatus('ready');
      }
    } catch (err) {
      console.error(err);
      setStatus('error');
    }
  };

  const onMouseMove = useCallback((e) => {
    if (status !== 'ready' || !imgRef.current) return;

    // Throttle: sadece her 250ms'de bir istek at
    if (timerRef.current) return;
    timerRef.current = setTimeout(() => { timerRef.current = null; }, 250);

    const rect = imgRef.current.getBoundingClientRect();
    const relX = e.clientX - rect.left;
    const relY = e.clientY - rect.top;

    // Oran hesapla: ekrandaki boyut -> gerçek piksel boyutu
    const scaleX = realSize.w / rect.width;
    const scaleY = realSize.h / rect.height;
    const realX = relX * scaleX;
    const realY = relY * scaleY;

    axios.post('http://localhost:8000/api/predict', {
      x: realX,
      y: realY,
      img_w: realSize.w,
      img_h: realSize.h,
    }).then((res) => {
      if (res.data.mask_png) {
        setMaskSrc('data:image/png;base64,' + res.data.mask_png);
      }
    }).catch(() => {});
  }, [status, realSize]);

  const onMouseLeave = () => {
    setMaskSrc(null);
  };

  const resetImage = () => {
    setImagePreview(null);
    setMaskSrc(null);
    setStatus('idle');
  };

  /* -------- UPLOAD EKRANI -------- */
  if (!imagePreview) {
    return (
      <div className="page-center">
        <h1 className="title">SAM Segment</h1>
        <p className="subtitle">Fotoğraf yükle, fare ile gezin, segmentasyonu gör.</p>
        <label className="upload-box">
          <input type="file" accept="image/*" onChange={handleFileChange} hidden />
          <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="#a78bfa" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4"/>
            <polyline points="17 8 12 3 7 8"/>
            <line x1="12" y1="3" x2="12" y2="15"/>
          </svg>
          <span>Fotoğraf Yükle</span>
        </label>
      </div>
    );
  }

  /* -------- SEGMENTASYON EKRANI -------- */
  return (
    <div className="page-center dark-bg">
      {/* Durum çubuğu */}
      <div className="status-bar">
        {status === 'processing' && <span className="status-processing">⏳ Resim analiz ediliyor… (CPU, ~5-15sn)</span>}
        {status === 'ready' && <span className="status-ready">✅ Hazır – fare ile gezin</span>}
        {status === 'error' && <span className="status-error">❌ Hata oluştu</span>}
        <button className="btn-back" onClick={resetImage}>Yeni Fotoğraf</button>
      </div>

      {/* Resim + maske katmanı */}
      <div
        className="image-wrapper"
        onMouseMove={onMouseMove}
        onMouseLeave={onMouseLeave}
        style={{ cursor: status === 'ready' ? 'crosshair' : 'wait' }}
      >
        <img
          ref={imgRef}
          src={imagePreview}
          alt="Yüklenen"
          className="main-image"
          draggable={false}
        />
        {maskSrc && (
          <img
            src={maskSrc}
            alt="mask"
            className="mask-overlay"
            draggable={false}
          />
        )}
      </div>
    </div>
  );
}

export default App;
