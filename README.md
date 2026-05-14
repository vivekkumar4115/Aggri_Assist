<<<<<<< HEAD
# Aggri Assist

## Overview
Aggri Assist is an AI-powered application designed to assist farmers with crop management, disease detection, and prevention methods. It integrates a user-friendly frontend, a robust backend, and machine learning models to deliver actionable insights.

## Features
- **Crop Disease Detection**: Identify crop diseases using AI models.
- **Fertilizer Guides**: Recommendations for optimal fertilizer usage.
- **Prevention Methods**: Tips to prevent crop diseases.
- **Weather Updates**: Real-time weather data for better planning.
- **User-Friendly Interface**: Accessible design for farmers.

## Tech Stack
- **Frontend**: React, TypeScript, TailwindCSS
- **Backend**: Python (FastAPI/Flask)
- **Machine Learning**: TensorFlow/Keras
- **Database**: SQLite (ChromaDB)

## Project Structure
```
project-root/
├── frontend/       # Frontend code (React, TypeScript)
├── backend/        # Backend code (FastAPI/Flask)
├── inference/      # Inference logic and ML models
├── assets/         # UI assets (images, fonts, etc.)
├── docs/           # Documentation
├── models/         # Placeholder for trained models
├── requirements.txt
├── package.json
├── README.md
├── .gitignore
└── setup.sh
```

## Quick Start

### Prerequisites
- Node.js and `pnpm` installed for the frontend.
- Python 3.8+ installed for the backend.

### Setup Instructions

#### 1. Clone the Repository
```bash
git clone <repo-url>
cd Aggri Assist
```

#### 2. Frontend Setup
```bash
cd frontend
pnpm install
pnpm run dev
```

#### 3. Backend Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

#### 4. Model Training (Optional)
If you need to train the model:
```bash
cd ml/training
python train.py
```
Place the trained model in the `models/` directory.

## Deployment
- **Frontend**: Compatible with Vercel.
- **Backend**: Compatible with Render/Railway.


## Contributing
1. Fork the repository.
2. Create a new branch:
   ```bash
   git checkout -b feature-branch
   ```
3. Commit your changes:
   ```bash
   git commit -m "Add new feature"
   ```
4. Push to the branch:
   ```bash
   git push origin feature-branch
   ```
5. Open a pull request.

## License
This project is licensed under the MIT License.
=======
# Aggri_Assist
>>>>>>> da18f801bb278d0475e6ce9d4c1ad2418eb66ccb
