
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.models import User
from app.ball_model import Ball
from app.prediction_model import Prediction
from app.dependencies import get_current_user
from app.prediction_window import is_prediction_open


router = APIRouter(
    prefix="/api/predictions",
    tags=["Predictions"]
)

MATCH_ID = "demo"
MAX_OVERS = 50
MAX_WICKETS = 10


class PredictionCreate(BaseModel):
    innings: int = Field(ge=1, le=2)
    over: int = Field(ge=0, le=49)
    bucket: str


@router.post("/")
def create_prediction(
    prediction_data: PredictionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    allowed_buckets = ["0-5", "6-10", "11+"]

    # Validate prediction bucket.
    if prediction_data.bucket not in allowed_buckets:
        raise HTTPException(
            status_code=400,
            detail="Bucket must be 0-5, 6-10, or 11+"
        )

    # Find the latest match cycle.
    latest_cycle = (
        db.query(Ball.match_cycle)
        .filter(Ball.match_id == MATCH_ID)
        .order_by(Ball.match_cycle.desc())
        .first()
    )

    current_cycle = latest_cycle[0] if latest_cycle else 1

    # Find the latest delivery in this cycle.
    latest_ball = (
        db.query(Ball)
        .filter(
            Ball.match_id == MATCH_ID,
            Ball.match_cycle == current_cycle
        )
        .order_by(Ball.seq.desc())
        .first()
    )

    active_innings = latest_ball.innings if latest_ball else 1

    if prediction_data.innings != active_innings:
        raise HTTPException(
            status_code=400,
            detail="Predictions are allowed only for the active innings"
        )

    # Get deliveries from the active innings.
    innings_balls = (
        db.query(Ball)
        .filter(
            Ball.match_id == MATCH_ID,
            Ball.match_cycle == current_cycle,
            Ball.innings == active_innings
        )
        .all()
    )

    legal_balls = sum(
        1 for ball in innings_balls if ball.is_legal
    )

    wickets = sum(
        1 for ball in innings_balls if ball.is_wicket
    )

    # Check whether the innings has completed.
    if legal_balls >= MAX_OVERS * 6 or wickets >= MAX_WICKETS:
        raise HTTPException(
            status_code=400,
            detail="This innings has completed. Predictions are closed."
        )

    # Determine the next available over.
    current_over = legal_balls // 6

    if prediction_data.over != current_over:
        raise HTTPException(
            status_code=400,
            detail=f"Prediction is locked. The next available over is {current_over}."
        )

    # Ensure the requested over has not started.
    over_started = (
        db.query(Ball.id)
        .filter(
            Ball.match_id == MATCH_ID,
            Ball.match_cycle == current_cycle,
            Ball.innings == active_innings,
            Ball.over_number == prediction_data.over
        )
        .first()
    )

    if over_started:
        raise HTTPException(
            status_code=400,
            detail="This over has already started. Predictions are locked."
        )

    # Check the backend prediction window.
    if not is_prediction_open(
        current_cycle,
        active_innings,
        prediction_data.over
    ):
        raise HTTPException(
            status_code=400,
            detail="Prediction window is closed. Wait for the next over."
        )

    # Check for an existing prediction.
    existing_prediction = (
        db.query(Prediction)
        .filter(
            Prediction.user_id == current_user.id,
            Prediction.match_id == MATCH_ID,
            Prediction.match_cycle == current_cycle,
            Prediction.innings == active_innings,
            Prediction.over_number == prediction_data.over
        )
        .first()
    )

    if existing_prediction:
        raise HTTPException(
            status_code=409,
            detail="You have already predicted for this over"
        )

    # Create the prediction.
    new_prediction = Prediction(
        user_id=current_user.id,
        match_id=MATCH_ID,
        match_cycle=current_cycle,
        innings=active_innings,
        over_number=prediction_data.over,
        bucket=prediction_data.bucket
    )

    try:
        db.add(new_prediction)
        db.commit()
        db.refresh(new_prediction)

    except IntegrityError:
        db.rollback()

        # Database-level protection against simultaneous duplicate requests.
        raise HTTPException(
            status_code=409,
            detail="You have already predicted for this over"
        )

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to save prediction. Please try again."
        )

    return {
        "message": "Prediction submitted successfully",
        "prediction": {
            "id": new_prediction.id,
            "match_cycle": new_prediction.match_cycle,
            "innings": new_prediction.innings,
            "over": new_prediction.over_number,
            "bucket": new_prediction.bucket,
            "points": new_prediction.points
        }
    }
