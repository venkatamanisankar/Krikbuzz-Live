# Krikbuzz Live 🏏

### A Live Cricket Match Centre with AI

Krikbuzz Live is a mobile-first cricket match centre that provides live match updates, ball-by-ball commentary, match predictions, leaderboard rankings, fan chat, and AI-powered match assistance.

The application includes an automated demo match (`demo`) that continuously generates cricket deliveries and broadcasts live updates to connected users.

## Features

- **Live Scoreboard:** Displays runs, wickets, overs, run rate, and innings information.
- **Ball-by-Ball Updates:** Shows live deliveries with WebSocket-based updates and reconnect recovery.
- **Match Predictions:** Allows fans to predict runs in an upcoming over.
- **Leaderboard:** Awards 10 points for an exact prediction and 3 points for an adjacent prediction.
- **Fan Chat:** Allows authenticated users to communicate with other fans.
- **Ask the Match:** Provides AI-powered answers based on available match information.
- **AI Commentary:** Generates short delivery commentary with fallback commentary when AI is unavailable.
- **Authentication:** JWT-based signup and login.
- **Role-Based Access:** Provides admin-only match simulation controls.
- **Persistent Storage:** Uses PostgreSQL for users, deliveries, predictions, and chat messages.

## Technology Stack

### Frontend
- React
- TypeScript
- Vite
- Tailwind CSS
- Axios
- React Router
- Lucide React

### Backend
- Python
- FastAPI
- SQLAlchemy
- PostgreSQL
- WebSockets
- JWT Authentication

### AI Integration
- Google Gemini API

## Project Structure

```text
krikbuzz-live/
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── auth.py
│   │   ├── auth_routes.py
│   │   ├── match_routes.py
│   │   ├── ball_routes.py
│   │   ├── simulator.py
│   │   ├── scoreboard.py
│   │   ├── prediction_routes.py
│   │   ├── leaderboard_routes.py
│   │   ├── chat_routes.py
│   │   ├── ask_routes.py
│   │   └── websocket_routes.py
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── context/
│   │   ├── pages/
│   │   └── services/
│   ├── package.json
│   └── vite.config.ts
│
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/venkatamanisankar/Krikbuzz-Live.git
cd Krikbuzz-Live
```

### 2. Backend Setup

Create and activate a Python virtual environment:

```bash
python -m venv venv
```

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
cd backend
pip install -r requirements.txt
```

Create a `.env` file in the backend directory and configure the required environment variables:

```env
DATABASE_URL=your_postgresql_connection_string
SECRET_KEY=your_secret_key
GEMINI_API_KEY=your_gemini_api_key
```

Start the backend:

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8080
```

Backend URL: `http://127.0.0.1:8080`

API documentation: `http://127.0.0.1:8080/docs`

### 3. Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
```

Create a `.env` file in the frontend directory:

```env
VITE_API_URL=http://127.0.0.1:8080
```

Start the frontend:

```bash
npm run dev
```

Frontend URL: `http://localhost:5173`

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/health` | Health check |
| POST | `/api/auth/signup` | User registration |
| POST | `/api/auth/login` | User login |
| GET | `/api/matches` | List matches |
| GET | `/api/matches/{id}/balls` | Retrieve ball history |
| POST | `/api/predictions` | Submit a prediction |
| GET | `/api/leaderboard` | View leaderboard |
| GET | `/api/chat` | Retrieve chat messages |
| POST | `/api/chat` | Send a chat message |
| POST | `/api/ask` | Ask the match |
| POST | `/api/admin/simulate` | Trigger a delivery (admin only) |
| WS | `/ws?matchId=demo` | Live match updates |

Authenticated endpoints require a valid Bearer token.

## Live Match Simulator

The application includes a continuously running demo match with ID `demo`.

The simulator generates cricket deliveries and stores them in PostgreSQL. Legal deliveries update the ball count, while extras are handled separately. Live events are broadcast to connected clients through WebSockets.

## Testing

Backend syntax verification:

```bash
python -m compileall app
```

Frontend production build:

```bash
npm run build
```

The application has also been manually checked for authentication, match updates, predictions, leaderboard scoring, chat rate limiting, admin authorization, and WebSocket reconnection.

## Notes

- Configure your own PostgreSQL database and API credentials before running the application.
- Do not commit `.env` files or expose API keys.
- AI features depend on the availability and quota of the configured Gemini API.
- The demo match is intended for demonstration and testing.

## Repository

GitHub: https://github.com/venkatamanisankar/Krikbuzz-Live

---

**Krikbuzz Live – Bringing cricket fans closer to every delivery.**