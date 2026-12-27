
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.ball_model import Ball


router = APIRouter(
    prefix="/api/matches",
    tags=["Ball-by-Ball"]
)


@router.get("/{match_id}/balls")
def get_match_balls(
    match_id: str,
    since: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    if match_id != "demo":
        raise HTTPException(
            status_code=404,
            detail="Match not found"
        )

    query = (
        db.query(Ball)
        .filter(
            Ball.match_id == match_id,
            Ball.seq > since
        )
    )

    # Initial history: fetch the latest deliveries.
    if since == 0:
        balls = (
            query
            .order_by(Ball.seq.desc())
            .limit(limit)
            .all()
        )

        balls.reverse()

    # Reconnection: fetch missed deliveries in sequence order.
    else:
        balls = (
            query
            .order_by(Ball.seq.asc())
            .limit(limit)
            .all()
        )

    return [
        {
            "seq": ball.seq,
            "match_cycle": ball.match_cycle,
            "innings": ball.innings,
            "over": ball.over_number,
            "ball": ball.ball_number,
            "batsman_runs": ball.batsman_runs,
            "extras": ball.extras,
            "total_runs": ball.total_runs,
            "is_legal": ball.is_legal,
            "is_wicket": ball.is_wicket,
            "wicket_type": ball.wicket_type,
            "commentary": ball.commentary
        }
        for ball in balls
    ]
