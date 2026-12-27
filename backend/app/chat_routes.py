 
import time
import re
from collections import defaultdict, deque

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.database import get_db
from app.chat_model import ChatMessage
from app.dependencies import get_current_user
from app.models import User
from app.websocket_manager import manager


router = APIRouter(
    prefix="/api/chat",
    tags=["Fan Chat"]
)

# Maximum 5 messages in 10 seconds.
user_message_times = defaultdict(deque)

# Basic local moderation.
BLOCKED_PATTERNS = [
    r"\b(kill yourself|i will kill you)\b",
    r"\b(death threat|rape threat)\b",
    r"\b(go die|hope you die)\b",
]

class ChatRequest(BaseModel):
    text: str = Field(min_length=1, max_length=500)


def check_rate_limit(user_id: int):
    now = time.monotonic()
    timestamps = user_message_times[user_id]

    while timestamps and now - timestamps[0] >= 10:
        timestamps.popleft()

    if len(timestamps) >= 5:
        raise HTTPException(
            status_code=429,
            detail="Maximum 5 messages allowed in 10 seconds."
        )

    timestamps.append(now)


def moderate_message(message: str) -> bool:
    """
    Local moderation.
    No external AI API calls.
    """

    normalized = message.lower()

    # Block common abusive patterns.
    for pattern in BLOCKED_PATTERNS:
        if re.search(pattern, normalized):
            return False

    # Reject messages containing suspicious repeated characters.
    if len(set(normalized)) == 1 and len(normalized) > 20:
        return False

    return True


@router.post("")
async def send_chat_message(
    request: ChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    message_text = request.text.strip()

    if not message_text:
        raise HTTPException(
            status_code=422,
            detail="Message cannot be empty."
        )

    check_rate_limit(current_user.id)

    # Local moderation: no Gemini request.
    if not moderate_message(message_text):
        raise HTTPException(
            status_code=422,
            detail="Message rejected by chat moderation."
        )

    chat_message = ChatMessage(
        user_id=current_user.id,
        match_id="demo",
        message=message_text,
        moderation_status="approved"
    )

    try:
        db.add(chat_message)
        db.commit()
        db.refresh(chat_message)

    except SQLAlchemyError as error:
        db.rollback()
        print("Chat database error:", error)

        raise HTTPException(
            status_code=500,
            detail="Unable to save chat message."
        )

    # Broadcast after successful database storage.
    try:
        await manager.broadcast(
            "demo",
            {
                "type": "chat",
                "id": chat_message.id,
                "username": current_user.username,
                "text": chat_message.message,
                "created_at": chat_message.created_at.isoformat()
            }
        )

    except Exception as error:
        print("Chat broadcast error:", error)

    return {
        "message": "Chat message sent successfully",
        "chat": {
            "id": chat_message.id,
            "username": current_user.username,
            "text": chat_message.message,
            "moderation_status": chat_message.moderation_status,
            "created_at": chat_message.created_at.isoformat()
        }
    }


@router.get("")
def get_chat_messages(
    db: Session = Depends(get_db)
):
    messages = (
        db.query(ChatMessage, User.username)
        .join(User, User.id == ChatMessage.user_id)
        .filter(
            ChatMessage.match_id == "demo",
            ChatMessage.moderation_status == "approved"
        )
        .order_by(ChatMessage.id.desc())
        .limit(100)
        .all()
    )

    return [
        {
            "id": message.id,
            "username": username,
            "text": message.message,
            "created_at": message.created_at.isoformat()
        }
        for message, username in reversed(messages)
    ]
