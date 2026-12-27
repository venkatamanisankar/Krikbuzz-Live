
from sqlalchemy.orm import Session

from app.ball_model import Ball
from app.prediction_model import Prediction


BUCKETS = ["0-5", "6-10", "11+"]


def get_bucket(runs: int) -> str:
    if runs <= 5:
        return "0-5"
    elif runs <= 10:
        return "6-10"
    return "11+"


def score_predictions(
    db: Session,
    match_id: str,
    match_cycle: int,
    innings: int,
    over_number: int,
    innings_completed: bool = False
):
    # Get deliveries from this exact match cycle and over
    balls = (
        db.query(Ball)
        .filter(
            Ball.match_id == match_id,
            Ball.match_cycle == match_cycle,
            Ball.innings == innings,
            Ball.over_number == over_number
        )
        .all()
    )

    # Wait until six legal deliveries are completed
    legal_balls = sum(
        1 for ball in balls if ball.is_legal
    )

    if legal_balls < 6 and not innings_completed:
        return

    # Calculate actual runs in the over
    actual_runs = sum(
        ball.total_runs for ball in balls
    )

    actual_bucket = get_bucket(actual_runs)
    actual_index = BUCKETS.index(actual_bucket)

    # Get predictions for this exact match cycle and over
    predictions = (
        db.query(Prediction)
        .filter(
            Prediction.match_id == match_id,
            Prediction.match_cycle == match_cycle,
            Prediction.innings == innings,
            Prediction.over_number == over_number
        )
        .all()
    )

    # Award points
    for prediction in predictions:
        predicted_index = BUCKETS.index(
            prediction.bucket
        )

        if prediction.bucket == actual_bucket:
            prediction.points = 10

        elif abs(predicted_index - actual_index) == 1:
            prediction.points = 3

        else:
            prediction.points = 0

    db.commit()

    print(
        f"Cycle {match_cycle} | "
        f"Innings {innings} | "
        f"Over {over_number} completed. "
        f"Runs: {actual_runs}, "
        f"Bucket: {actual_bucket}"
    )

