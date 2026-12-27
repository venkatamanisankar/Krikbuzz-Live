# Krikbuzz Live - System Architecture

## Overview
A mobile-first cricket match centre with live scores, predictions, leaderboard, fan chat and AI features.

## Technology Stack
- Frontend: React, TypeScript, Vite, Tailwind CSS
- Backend: Python, FastAPI
- Database: PostgreSQL
- ORM: SQLAlchemy
- Real-time: WebSockets
- Authentication: JWT
- AI: Google Gemini API
- Hosting: Vercel and Render

## Architecture Diagram
``mermaid
flowchart TD
    A[Fans] --> B[React Frontend]
    B --> C[FastAPI Backend]
    C --> D[JWT Authentication]
    C --> E[PostgreSQL]
    C --> F[WebSocket Manager]
    C --> G[Match Simulator]
    C --> H[AI Service]
    H --> I[Gemini API]
    G --> E
    G --> F
    F --> B
    C --> J[Fan Chat]
    J --> E
    J --> F
``
