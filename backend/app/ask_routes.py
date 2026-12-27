
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.ball_model import Ball
from app.dependencies import get_current_user
from app.ai_service import generate_match_answer
from app.scoreboard import calculate_score


router = APIRouter(
    prefix="/api/ask",
    tags=["Ask the Match"]
)


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=500)


@router.post("")
def ask_match(
    request: AskRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    # Find the latest match cycle
    latest_ball = (
        db.query(Ball)
        .filter(Ball.match_id == "demo")
        .order_by(Ball.seq.desc())
        .first()
    )

    if not latest_ball:
        raise HTTPException(
            status_code=404,
            detail="No match data is available yet."
        )

    match_cycle = latest_ball.match_cycle

    # Retrieve deliveries from the current match cycle
    balls = (
        db.query(Ball)
        .filter(
            Ball.match_id == "demo",
            Ball.match_cycle == match_cycle
        )
        .order_by(Ball.seq.asc())
        .all()
    )

    innings_scores = {}

    for innings_number in (1, 2):
        innings_balls = [
            ball for ball in balls
            if ball.innings == innings_number
        ]

        if innings_balls:
            innings_scores[f"innings_{innings_number}"] = (
                calculate_score(innings_balls)
            )

    # Include recent deliveries as additional match context
    recent_balls = [
        {
            "innings": ball.innings,
            "over": ball.over_number,
            "ball": ball.ball_number,
            "runs": ball.total_runs,
            "wicket": ball.is_wicket,
            "commentary": ball.commentary
        }
        for ball in balls[-12:]
    ]

    match_context = {
        "match_id": "demo",
        "match_cycle": match_cycle,
        "current_innings": latest_ball.innings,
        "current_over": latest_ball.over_number,
        "innings_scores": innings_scores,
        "recent_deliveries": recent_balls
    }

    try:
        answer = generate_match_answer(
            request.question,
            match_context
        )

        return {
            "question": request.question,
            "answer": answer
        }

    except Exception as error:
        print("Ask Match AI error:", error)

        raise HTTPException(
            status_code=503,
            detail="Match AI is temporarily unavailable. Please try again."
        )
