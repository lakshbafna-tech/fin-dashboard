# Financial Analyzer (Web App)

Upload Excel/PDF financial statements, view tables + charts, and get AI-style insights with a tone toggle.

## Run (local)

### Backend
```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app:app --reload --port 8000
```

### Frontend
```bash
cd ../frontend
npm install
npm run dev
```

Open: http://localhost:3000
