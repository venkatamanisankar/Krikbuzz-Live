 
import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine

# Import all models so SQLAlchemy registers their tables
from app.models import User
from app.ball_model import Ball
from app.prediction_model import Prediction
from app.chat_model import ChatMessage

from app.prediction_routes import router as prediction_router
from app.auth_routes import router as auth_router
from app.match_routes import router as match_router
from app.ball_routes import router as ball_router
from app.simulator import simulate_balls
from app.websocket_routes import router as websocket_router
from app.leaderboard_routes import router as leaderboard_router
from app.chat_routes import router as chat_router
from app.ask_routes import router as ask_router
from app.admin_routes import router as admin_router


@asynccontextmanager
async def lifespan(app: FastAPI):

    # Create missing database tables before starting the simulator
    Base.metadata.create_all(bind=engine)

    print("Database tables checked and initialized successfully.")

    # Start the live cricket simulator only after database initialization
    simulator_task = asyncio.create_task(simulate_balls())

    yield

    # Stop simulator during application shutdown
    simulator_task.cancel()

    try:
        await simulator_task
    except asyncio.CancelledError:
        pass


app = FastAPI(
    title="Krikbuzz Live API",
    description="Real-time cricket match centre with AI",
    version="1.0.0",
    lifespan=lifespan
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://krikbuzz-live-omega-blond.vercel.app"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(auth_router)
app.include_router(match_router)
app.include_router(ball_router)
app.include_router(websocket_router)
app.include_router(prediction_router)
app.include_router(leaderboard_router)
app.include_router(chat_router)
app.include_router(ask_router)
app.include_router(admin_router)


@app.get("/api/health")
async def health_check():
    return {"status": "ok"}


@app.get("/")
async def root():
    return {"message": "Welcome to Krikbuzz Live"}


