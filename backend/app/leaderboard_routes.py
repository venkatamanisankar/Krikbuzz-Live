
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, case

from app.database import get_db
from app.models import User
from app.prediction_model import Prediction


router = APIRouter(
    prefix="/api",
    tags=["Leaderboard"]
)


@router.get("/leaderboard")
def get_leaderboard(
    db: Session = Depends(get_db)
):
    results = (
        db.query(
            User.id,
            User.username,

            func.coalesce(
                func.sum(Prediction.points), 0
            ).label("total_points"),

            func.count(Prediction.id).label(
                "total_predictions"
            ),

            func.sum(
                case(
                    (Prediction.points == 10, 1),
                    else_=0
                )
            ).label("exact_predictions"),

            func.sum(
                case(
                    (Prediction.points == 3, 1),
                    else_=0
                )
            ).label("adjacent_predictions")

        )
        .join(
            Prediction,
            Prediction.user_id == User.id
        )
        .filter(
            Prediction.match_id == "demo"
        )
        .group_by(
            User.id,
            User.username
        )
        .order_by(
            func.sum(Prediction.points).desc(),
            User.username.asc()
        )
        .all()
    )

    leaderboard = []

    for index, user in enumerate(results, start=1):
        leaderboard.append({
            "rank": index,
            "user_id": user.id,
            "username": user.username,
            "points": int(user.total_points or 0),
            "total_predictions": user.total_predictions,
            "exact_predictions": int(
                user.exact_predictions or 0
            ),
            "adjacent_predictions": int(
                user.adjacent_predictions or 0
            )
        })

    return {
        "match_id": "demo",
        "leaderboard": leaderboard
    }
