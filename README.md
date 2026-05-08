# ExchangeTracker

A full-stack real-time currency and cryptocurrency exchange rate monitoring app with live WebSocket updates, price alerts, and historical rate visualization.

![Dashboard](screenshot.png)

## Features

- **Live FX Rates** — Real-time USD exchange rates against EUR, GBP, JPY, CAD, AUD via Frankfurter API
- **Crypto Rates** — Live Bitcoin, Ethereum, and Solana prices via CoinGecko API
- **WebSocket Updates** — Rates pushed to all connected clients every 30 seconds
- **Price Alerts** — Set alerts for when a pair goes above or below a target rate
- **Rate History** — Historical rate data stored in PostgreSQL and visualized with Plotly.js
- **JWT Authentication** — Secure user registration and login

## Tech Stack

**Backend**
- Python, FastAPI
- PostgreSQL + SQLAlchemy
- WebSockets
- JWT Authentication (python-jose, passlib)
- httpx for async API calls

**Frontend**
- React, TypeScript, Tailwind CSS
- Plotly.js for charts
- Axios for API calls

**APIs**
- [Frankfurter](https://www.frankfurter.app/) — FX rates (free, no key required)
- [CoinGecko](https://www.coingecko.com/en/api) — Crypto prices (free tier)

## Getting Started

### Prerequisites
- Python 3.10+
- Node.js 18+
- PostgreSQL 16

### Backend Setup

1. Clone the repo
```bash
   git clone https://github.com/akank2005/exchange-tracker.git
   cd exchange-tracker/backend
```

2. Install dependencies
```bash
   pip install fastapi uvicorn sqlalchemy psycopg2-binary passlib[bcrypt] python-jose[cryptography] python-dotenv httpx websockets bcrypt==4.0.1 email-validator
```

3. Create a `.env` file in the `backend` folder
DATABASE_URL=postgresql://postgres:yourpassword@localhost:5432/exchange_tracker
SECRET_KEY=your_secret_key_here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

4. Create the database in PostgreSQL
```sql
   CREATE DATABASE exchange_tracker;
```

5. Run the backend
```bash
   python main.py
```

   Server runs at `http://127.0.0.1:8000`
   API docs at `http://127.0.0.1:8000/docs`

### Frontend Setup

1. Install dependencies
```bash
   cd frontend
   npm install
```

2. Start the frontend
```bash
   npm start
```

   App runs at `http://localhost:3000`

## Project Structure
exchange-tracker/
├── backend/
│   ├── main.py
│   └── app/
│       ├── main.py
│       ├── models.py
│       ├── database.py
│       ├── schemas.py
│       ├── auth.py
│       └── routers/
│           ├── auth.py
│           ├── rates.py
│           ├── alerts.py
│           └── websocket.py
└── frontend/
└── src/
├── App.tsx
├── pages/
│   ├── Login.tsx
│   └── Dashboard.tsx
├── components/
│   ├── RateTicker.tsx
│   ├── RateChart.tsx
│   └── AlertPanel.tsx
└── services/
├── api.ts
└── websocket.ts

## API Endpoints

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/auth/register` | Register a new user | No |
| POST | `/auth/login` | Login and get JWT token | No |
| GET | `/rates/live` | Fetch live FX and crypto rates | No |
| GET | `/rates/history/{pair}` | Get rate history for a pair | No |
| POST | `/alerts/` | Create a price alert | Yes |
| GET | `/alerts/` | Get all alerts for current user | Yes |
| DELETE | `/alerts/{id}` | Delete an alert | Yes |
| POST | `/alerts/check` | Check and trigger alerts | Yes |
| WS | `/ws/rates` | WebSocket for live rate updates | No |
| GET | `/health` | Health check | No |

