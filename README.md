 
# 🏏 Krikbuzz Live
### A Live Cricket Match Centre with AI

Krikbuzz Live is a mobile-first cricket match centre that provides real-time match updates, ball-by-ball commentary, match predictions, leaderboard rankings, fan chat, and AI-powered match assistance.

The application includes an automated demo match (`demo`) that continuously generates cricket deliveries and broadcasts live updates to connected users through WebSockets.

## Features

- **Live Scoreboard:** Displays runs, wickets, overs, run rate, and innings information.
- **Ball-by-Ball Updates:** Shows live deliveries with WebSocket-based updates and reconnect recovery.
- **Match Predictions:** Allows fans to predict runs in an upcoming over.
- **Leaderboard:** Awards 10 points for an exact prediction and 3 points for an adjacent prediction.
- **Fan Chat:** Allows authenticated users to communicate with other fans using local keyword-based moderation and rate limiting.
- **Ask the Match:** Provides AI-powered answers based on available match information.
- **AI Commentary:** Generates short, exciting delivery commentary with fallback commentary when AI is unavailable.
- **Authentication:** Supports JWT-based user registration and login.
- **Role-Based Access:** Provides admin-only match simulation controls.
- **Persistent Storage:** Uses PostgreSQL to store users, deliveries, predictions, and chat messages.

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
- AI-powered cricket commentary
- Ask the Match AI assistant
- Local keyword-based Fan Chat moderation (does not use Gemini API)

## Project Structure

```text
krikbuzz-live/
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── auth_routes.py
│   │   ├── models.py
│   │   ├── ball_model.py
│   │   ├── prediction_model.py
│   │   ├── chat_model.py
│   │   ├── match_routes.py
│   │   ├── ball_routes.py
│   │   ├── simulator.py
│   │   ├── scoreboard.py
│   │   ├── prediction_routes.py
│   │   ├── leaderboard_routes.py
│   │   ├── chat_routes.py
│   │   ├── ask_routes.py
│   │   ├── admin_routes.py
│   │   ├── ai_service.py
│   │   ├── websocket_routes.py
│   │   └── websocket_manager.py
│   │
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── context/
│   │   ├── pages/
│   │   └── services/
│   │
│   ├── package.json
│   └── vite.config.ts
│
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/venkatamanisankar/Krikbuzz-Live.git

cd Krikbuzz-Live
```

### 2. Backend Setup

Create a Python virtual environment:

```bash
python -m venv venv
```

Activate the virtual environment.

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Navigate to the backend directory:

```bash
cd backend
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

### 3. Environment Configuration

Create a `.env` file inside the backend directory.

Configure the following environment variables:

```env
DATABASE_URL=your_postgresql_connection_string
SECRET_KEY=your_secret_key
GEMINI_API_KEY=your_gemini_api_key
```

Use your own PostgreSQL connection string, secure secret key, and Gemini API key.

### 4. Start the Backend Server

Run:

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8080
```

Backend URL:

http://127.0.0.1:8080

API Documentation:

http://127.0.0.1:8080/docs

Health Check:

http://127.0.0.1:8080/api/health

### 5. Frontend Setup

Open another terminal and navigate to the frontend directory:

```bash
cd frontend
```

Install frontend dependencies:

```bash
npm install
```

Create a `.env` file inside the frontend directory:

```env
VITE_API_URL=http://127.0.0.1:8080
```

Start the frontend development server:

```bash
npm run dev
```

Frontend URL:

http://localhost:5173

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/health` | Backend health check |
| POST | `/api/auth/signup` | User registration |
| POST | `/api/auth/login` | User login |
| GET | `/api/matches` | Retrieve available matches |
| GET | `/api/matches/{id}/balls` | Retrieve ball history |
| POST | `/api/predictions` | Submit a match prediction |
| GET | `/api/leaderboard` | View leaderboard rankings |
| GET | `/api/chat` | Retrieve fan chat messages |
| POST | `/api/chat` | Send a fan chat message |
| POST | `/api/ask` | Ask the Match |
| POST | `/api/admin/simulate` | Trigger an immediate delivery (admin only) |
| WS | `/ws?matchId=demo` | Receive live match updates |

Authenticated endpoints require a valid Bearer token.

## Live Match Simulator

Krikbuzz Live includes a continuously running automated demo match with the ID `demo`.

The simulator:

- Automatically generates cricket deliveries.
- Stores delivery information in PostgreSQL.
- Updates runs, wickets, overs, and innings.
- Generates AI commentary when the Gemini service is available.
- Uses fallback commentary when AI is unavailable.
- Broadcasts live match updates through WebSockets.

The simulator is designed to provide a continuously active demonstration match.

## Fan Chat System

The Fan Chat module allows authenticated users to communicate during the live match.

Features include:

- Message submission and retrieval.
- PostgreSQL-based message persistence.
- Local keyword-based message moderation.
- Rate limiting of 5 messages per user in 10 seconds.
- WebSocket broadcasting of approved messages.

Fan Chat uses local moderation and does not consume Gemini API requests.

Note: Local keyword-based moderation is a lightweight filter and is not a comprehensive AI moderation system.

## AI Features

Krikbuzz Live integrates the Google Gemini API for:

### AI Commentary
Generates short cricket commentary based on delivery information.

### Ask the Match
Answers fan questions using the available match context.

AI functionality depends on the configured Gemini API key, model availability, and applicable API quotas.

Fan Chat moderation operates independently of Gemini.

## Database

PostgreSQL is used for persistent application data, including:

- User accounts and authentication details.
- Ball-by-ball delivery records.
- Match predictions.
- Fan chat messages.

SQLAlchemy is used for database interaction.

## Testing

The following commands can be used for basic application verification.

### Backend Syntax Verification

```bash
python -m compileall app
```

### Frontend Production Build

```bash
npm run build
```

### Backend Health Check

```bash
curl http://127.0.0.1:8080/api/health
```

Expected response:

```json
{
  "status": "ok"
}
```

## Security and Configuration Notes

- Configure your own PostgreSQL database and API credentials.
- Never commit `.env` files or expose API keys.
- Use secure passwords and JWT secret keys.
- Authenticated API endpoints require valid access tokens.
- Administrative operations require appropriate authorization.
- AI features depend on external API availability and quota.
- Fan Chat uses local keyword-based moderation.

## Future Enhancements

- Advanced chat moderation.
- Improved AI match analysis.
- Enhanced match statistics and visualizations.
- Additional cricket tournament support.
- Improved real-time fan engagement features.

## Repository

GitHub:

https://github.com/venkatamanisankar/Krikbuzz-Live

---

**Krikbuzz Live – Bringing cricket fans closer to every delivery.** 🏏
