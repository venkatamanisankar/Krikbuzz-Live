
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.ball_model import Ball
from app.scoreboard import calculate_score


router = APIRouter(
    prefix="/api/matches",
    tags=["Matches"]
)


@router.get("/")
def get_matches(db: Session = Depends(get_db)):

    # Find the latest demo match cycle.
    latest_cycle = (
        db.query(Ball.match_cycle)
        .filter(Ball.match_id == "demo")
        .order_by(Ball.match_cycle.desc())
        .first()
    )

    current_cycle = latest_cycle[0] if latest_cycle else 1

    innings_scores = []

    # Calculate scores for both innings.
    for innings_number in [1, 2]:

        balls = (
            db.query(Ball)
            .filter(
                Ball.match_id == "demo",
                Ball.match_cycle == current_cycle,
                Ball.innings == innings_number
            )
            .order_by(Ball.seq.asc())
            .all()
        )

        score = calculate_score(balls)

        innings_scores.append({
            "innings": innings_number,
            **score
        })

    # Determine current innings using saved deliveries.
    # Extras also count as evidence that an innings has started.
    second_innings_started = (
        db.query(Ball.id)
        .filter(
            Ball.match_id == "demo",
            Ball.match_cycle == current_cycle,
            Ball.innings == 2
        )
        .first()
    ) is not None

    current_innings = 2 if second_innings_started else 1

    return [{
        "id": "demo",
        "name": "Krikbuzz Live Demo Match",
        "status": "live",
        "team1": "India",
        "team2": "Australia",
        "venue": "Demo Cricket Stadium",
        "match_cycle": current_cycle,
        "current_innings": current_innings,
        "innings_scores": innings_scores
    }]
