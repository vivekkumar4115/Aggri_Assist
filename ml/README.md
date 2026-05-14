# AgriAssist — Crop Disease Detection System

End-to-end ML pipeline for rice plant disease detection integrated with the React Native app.

---

## Project Structure

```
ml/
├── dataset/
│   └── download_dataset.py     ← Step 1: Download & split dataset
├── training/
│   └── train.py                ← Step 2: Train & export model
├── api/
│   ├── main.py                 ← Step 3: FastAPI inference server
│   ├── predictor.py            ← TFLite/Keras model loader
│   ├── response_mapper.py      ← Raw prediction → app JSON schema
│   └── requirements.txt
├── utils/
│   ├── label_map.py            ← Disease names, recommendations, metadata
│   └── augmentation.py        ← Image augmentation & preprocessing
├── data/                       ← Auto-created by download_dataset.py
│   ├── train/
│   ├── validation/
│   ├── test/
│   └── class_names.txt
└── models/                     ← Auto-created by train.py
    ├── crop_model.h5
    └── crop_model.tflite

src/services/
└── cropScannerService.js       ← React Native API client
```

---

## Quick Start (Run in Order)

### Prerequisites

```bash
pip install -r ml/api/requirements.txt
```

Set up Kaggle credentials for kagglehub (one-time):
```bash
pip install kagglehub
# Log in with your Kaggle account:
python -c "import kagglehub; kagglehub.login()"
```

---

### Step 1 — Download Dataset

```bash
cd d:\Project\abc
python ml/dataset/download_dataset.py
```

**What it does:**
- Downloads `jay7080dev/rice-plant-diseases-dataset` via kagglehub
- Auto-detects class folders (no manual setup needed)
- Splits into `train (75%) / validation (15%) / test (10%)`
- Removes corrupt images automatically
- Saves `ml/data/class_names.txt`

---

### Step 2 — Train Model

```bash
# MobileNetV2 (recommended — fast + accurate)

python ml/training/train.py
# EfficientNetB0 (higher accuracy, slower inference)
python ml/training/train.py --backbone efficientnet
```

**What it does:**
- Phase 1: Trains only the classifier head (frozen backbone)
- Phase 2: Fine-tunes last 30 backbone layers with low LR
- Callbacks: EarlyStopping, ReduceLROnPlateau, ModelCheckpoint
- Exports `ml/models/crop_model.h5` and `ml/models/crop_model.tflite`

**Expected output:** 95%+ test accuracy on the rice disease dataset.

---

### Step 3 — Start API Server

```bash
cd d:\Project\abc\ml
uvicorn api.main:app --host 0.0.0.0 --port 8000
```

**Test it works:**
```bash
curl -X POST http://localhost:8000/analyze-crop \
  -F "image=@path/to/leaf.jpg"
```

Or visit `http://localhost:8000/docs` for the interactive Swagger UI.

---

### Step 4 — Connect React Native App

The React Native integration is already wired. Just update the server IP in:

```js
// src/services/cropScannerService.js  (line ~22)
const API_BASE_URL = 'http://10.0.2.2:8000';    // Android emulator
// const API_BASE_URL = 'http://192.168.1.X:8000'; // Physical device (use your WiFi IP)
```

Install the image picker package if not already installed:
```bash
npm install react-native-image-picker
npx react-native run-android
```

---

## API Reference

### `POST /analyze-crop`

**Input:** `multipart/form-data` with field `image` (JPEG or PNG)

**Response:**
```json
{
  "crop": {
    "name": "Rice",
    "scientificName": "Oryza sativa",
    "confidence": 92
  },
  "health": {
    "status": "diseased",
    "confidence": 92
  },
  "disease": {
    "name": "Leaf Blast",
    "severity": "Severe",
    "affectedArea": "30–60%",
    "image": "🍂"
  },
  "recommendations": [
    {
      "id": 1,
      "type": "treatment",
      "title": "Apply Tricyclazole",
      "description": "Spray Tricyclazole 75% WP @ 0.6g/litre immediately.",
      "urgent": true
    }
  ]
}
```

---

## Supported Disease Classes

| Class | Severity |
|---|---|
| Bacterial Leaf Blight | Severe |
| Brown Spot | Moderate |
| Healthy | None |
| Leaf Blast | Severe |
| Leaf Scald | Moderate |
| Narrow Brown Leaf Spot | Mild |
| Rice Hispa | Moderate |
| Sheath Blight | Severe |
| Tungro | Severe |

---

## Offline (TFLite) Plan

The model is already exported as `crop_model.tflite` (quantised, ~5–15 MB).

To run it directly on device without a server, integrate using:
- **React Native:** `react-native-tensorflow-lite` or `@tensorflow/tfjs-react-native`
- **Bundle** `crop_model.tflite` in `android/app/src/main/assets/`
- Call inference directly in `cropScannerService.js` via the TFLite bindings
