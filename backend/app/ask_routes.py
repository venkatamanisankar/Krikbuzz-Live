 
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


def generate_fallback_answer(question, match_context):
    """
    Answer basic cricket questions using actual database data.
    India bats first and Australia bats second in the demo match.
    Never invent missing match information.
    """

    question_lower = question.lower()
    current_innings = match_context["current_innings"]
    innings_scores = match_context["innings_scores"]

    # Identify the requested team or innings.
    if "india" in question_lower:
        selected_innings = 1
        team_name = "India"

    elif "australia" in question_lower:
        selected_innings = 2
        team_name = "Australia"

    elif "first innings" in question_lower:
        selected_innings = 1
        team_name = "India"

    elif "second innings" in question_lower:
        selected_innings = 2
        team_name = "Australia"

    else:
        selected_innings = current_innings
        team_name = "Current innings"

    selected_score = innings_scores.get(
        f"innings_{selected_innings}"
    )

    # Handle score-related questions.
    score_keywords = [
        "score",
        "runs",
        "run rate",
        "wickets",
        "overs",
        "current innings",
        "current status",
        "india",
        "australia",
        "first innings",
        "second innings"
    ]

    if any(word in question_lower for word in score_keywords):

        if not selected_score:
            return (
                f"{team_name}'s innings score "
                "is not available yet."
            )

        runs = selected_score["runs"]
        wickets = selected_score["wickets"]
        overs = selected_score["overs"]
        run_rate = selected_score["run_rate"]

        return (
            f"{team_name}: {runs}/{wickets} "
            f"in {overs} overs. "
            f"Run rate: {run_rate} runs per over."
        )

    # Handle recent delivery questions.
    if any(word in question_lower for word in [
        "latest ball",
        "last ball",
        "recent delivery"
    ]):

        recent = match_context["recent_deliveries"]

        if not recent:
            return "No recent delivery information is available."

        latest = recent[-1]

        return (
            f"Latest delivery: innings {latest['innings']}, "
            f"over {latest['over']}, "
            f"{latest['runs']} runs. "
            f"Wicket: {'Yes' if latest['wicket'] else 'No'}. "
            f"Commentary: "
            f"{latest['commentary'] or 'Not available.'}"
        )

    return None


@router.post("")
def ask_match(
    request: AskRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    # Find the latest delivery.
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

    # Retrieve deliveries from the current match cycle.
    balls = (
        db.query(Ball)
        .filter(
            Ball.match_id == "demo",
            Ball.match_cycle == match_cycle
        )
        .order_by(Ball.seq.asc())
        .all()
    )

    # Calculate scores separately for both innings.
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

    # Collect the latest 12 deliveries.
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

    # Build actual match context.
    match_context = {
        "match_id": "demo",
        "match_cycle": match_cycle,
        "current_innings": latest_ball.innings,
        "current_over": latest_ball.over_number,
        "innings_scores": innings_scores,
        "recent_deliveries": recent_balls
    }

    # Try Gemini first.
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

        # Use database-based fallback when Gemini is unavailable.
        fallback_answer = generate_fallback_answer(
            request.question,
            match_context
        )

        if fallback_answer:
            return {
                "question": request.question,
                "answer": fallback_answer
            }

        raise HTTPException(
            status_code=503,
            detail=(
                "AI is temporarily unavailable. "
                "This question cannot currently be answered "
                "using available match statistics."
            )
        )
