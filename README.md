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

## 📸 Screenshots

### Home — Credit Score Dashboard
<a href="https://github.com/user-attachments/assets/270c3888-1834-40e8-808f-70d21141b073">
  <img src="https://github.com/user-attachments/assets/270c3888-1834-40e8-808f-70d21141b073" height="500" />
</a>

### Spending Insights
<a href="https://github.com/user-attachments/assets/81ffa937-de55-423d-9c1b-7271bc33a8d6">
  <img src="https://github.com/user-attachments/assets/81ffa937-de55-423d-9c1b-7271bc33a8d6" height="500" />
</a>

### Spending Categories
<a href="https://github.com/user-attachments/assets/76224235-17d2-40b9-8c85-a7e94a27166f">
  <img src="https://github.com/user-attachments/assets/76224235-17d2-40b9-8c85-a7e94a27166f" height="500" />
</a>

### AI Coach
<a href="https://github.com/user-attachments/assets/92ae5fa3-f76f-4d7c-9dfa-2a368e608ada">
  <img src="https://github.com/user-attachments/assets/92ae5fa3-f76f-4d7c-9dfa-2a368e608ada" height="500" />
</a>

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
