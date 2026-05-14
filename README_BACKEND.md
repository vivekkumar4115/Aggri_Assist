# AgriAssist Backend & ML API

AgriAssist is an AI-powered smart farming backend that provides crop disease detection and personalized agricultural advice using Retrieval-Augmented Generation (RAG).

**Note:** This repository currently houses only the backend infrastructure and machine learning models. The frontend client has been decoupled/removed.

## 🚀 Features

- **Crop Disease Detection**: Upload crop images (currently specialized for Rice plant diseases) to receive AI-powered health diagnosis, disease identification, and severity analysis using a trained CNN (MobileNetV2/EfficientNet).
- **RAG Advisory API**: Get personalized treatment and farming advice generated via a Retrieval-Augmented Generation vector store.
- **RESTful API**: Fast and robust API built with FastAPI.

## 📂 Project Structure

```
abc/
├── backend/                  # FastAPI Application
│   ├── api.py                # API Routes (/detect-disease, /rag-suggestion)
│   ├── main.py               # App entry point & initialization
│   ├── ml/                   # ML inference wrappers
│   └── rag/                  # RAG vector store integration
└── ml/                       # Machine Learning Training Pipeline
    ├── dataset/              # Kaggle dataset download & split scripts
    ├── training/             # CNN training scripts
    ├── models/               # Saved models (.h5, .tflite)
    ├── api/                  # Standalone ML API scripts
    └── utils/                # Data augmentation & mapping utilities
```

## ⚙️ Setup & Installation

### Prerequisites
- Python 3.9+ 
- Dependencies listed in the respective `requirements.txt`

### 1. Environment Variables
Create a `.env` file in the `backend/` directory (you can copy `.env.example` if it exists) and configure any required API keys (e.g., LLM keys for RAG).

### 2. Install Dependencies
```bash
# Install backend dependencies (update path as needed)
pip install -r backend/requirements.txt

# Or ML pipeline dependencies
pip install -r ml/api/requirements.txt
```

## 🏃 Running the Backend

Start the FastAPI development server:

```bash
uvicorn backend.main:app --host 0.0.0.0 --port 8001 --reload
```

The server will initialize the CNN model and the RAG vector store on startup. 
- **API Documentation (Swagger UI)**: http://localhost:8001/docs
- **Health Check**: http://localhost:8001/

## 🧠 ML Training Pipeline

If you want to train the model from scratch or download the dataset:

1. **Download Dataset**:
   ```bash
   python ml/dataset/download_dataset.py
   ```
2. **Train Model**:
   ```bash
   python ml/training/train.py
   ```
   *(See `ml/README.md` for more detailed instructions on the ML pipeline).*

## 📄 License
ISC

## 👤 Author
AgriAssist Team
