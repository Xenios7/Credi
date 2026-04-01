# 💳 Credi

An AI-powered personal finance coach that tracks spending, classifies transactions using machine learning, and provides actionable insights to improve your credit score.

> Built during a Hackathon.
## Features

- **Credit Score Dashboard** — Overall (0-1000) and monthly (0-100) scores with trend tracking
- **AI Coach** — Personalized suggestions and challenges to boost your score
- **Spending Insights** — Compare this month vs last month across multiple bank accounts (BoC, Revolut)
- **Category Breakdown** — Spending categorized automatically (groceries, entertainment, gambling flags, etc.)
- **Goals & Challenges** — Activate AI-suggested goals and track progress with streaks
- **Warning System** — Severity-based alerts for risky spending behavior
- **ML Transaction Classifier** — scikit-learn model that classifies transactions by category

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React, TypeScript, Vite |
| Styling | Tailwind CSS |
| Backend | FastAPI (Python) |
| ML Model | scikit-learn (TF-IDF + classifier) |
| Database | SQLite |

## Running the Project

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --reload --port 8000
```

### Frontend
```bash
npm install
npm run dev
```

Open `http://localhost:5173` in your browser.

## Project Structure
```
credi/
├── backend/
│   ├── app.py                 # FastAPI endpoints
│   ├── credi_tx_classifier.py # ML transaction classifier
│   ├── database.py            # SQLite models
│   └── requirements.txt
├── src/
│   ├── pages/
│   │   ├── Home.tsx           # Score dashboard & warnings
│   │   ├── Coach.tsx          # AI suggestions & challenges
│   │   ├── Spending.tsx       # Spending charts & categories
│   │   └── Goals.tsx          # Goals & challenge tracking
│   ├── components/            # UI components
│   ├── store/crediStore.ts    # Zustand global state
│   └── types/credi.ts         # TypeScript interfaces
```

## Notes

Hackathon project exploring AI-assisted personal finance. The ML model classifies transaction descriptions into spending categories using TF-IDF vectorization.
