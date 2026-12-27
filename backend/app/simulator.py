
import asyncio
import random
import time

from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.ball_model import Ball
from app.websocket_manager import manager
from app.scoring import score_predictions
from app.prediction_window import (
    open_prediction_window,
    close_prediction_window,
)
from app.ai_service import generate_commentary


MATCH_ID = "demo"
BALL_INTERVAL = 3

# Gemini API settings
AI_COMMENTARY_INTERVAL = 300  # 5 minutes
AI_QUOTA_COOLDOWN = 18 * 60 * 60  # 18 hours

MAX_OVERS = 50
MAX_WICKETS = 10

last_ai_request_time = 0
ai_quota_blocked_until = 0.0

last_prediction_over = None
last_prediction_cycle = None
last_prediction_innings = None

# Allows an admin to request an immediate delivery.
simulation_trigger = asyncio.Event()


def trigger_next_delivery():
    """Request an immediate delivery from the running simulator."""
    simulation_trigger.set()


def generate_fallback_commentary(ball_data: dict) -> str:
    """Generate instant commentary without using the Gemini API."""

    runs = ball_data["total_runs"]
    batsman_runs = ball_data["batsman_runs"]
    extras = ball_data["extras"]

    if ball_data["is_wicket"]:
        return (
            f"WICKET! {ball_data['wicket_type']} dismissal! "
            "A crucial breakthrough for the bowling side!"
        )

    if extras > 0 and batsman_runs == 0:
        return f"Extra delivery! {extras} extra run added to the scoreboard."

    if batsman_runs == 6:
        return "SIX! Magnificently struck, sending the ball over the boundary!"

    if batsman_runs == 4:
        return "FOUR! A brilliant boundary adds four runs to the total!"

    if runs == 0:
        return "Dot ball! The bowler keeps the batting side under pressure."

    if runs == 1:
        return "A quick single! The batting side rotates the strike."

    if runs == 2:
        return "Good running between the wickets! Two runs added."

    if runs == 3:
        return "Excellent running! They come back for three runs."

    return f"{runs} runs added to the scoreboard from this delivery!"


async def generate_and_save_commentary(ball_data: dict, ball_id: int):
    """Generate AI commentary independently without blocking the match."""

    global ai_quota_blocked_until

    db = SessionLocal()

    try:
        commentary = await asyncio.to_thread(
            generate_commentary,
            ball_data
        )

        ball = db.query(Ball).filter(
            Ball.id == ball_id
        ).first()

        if not ball:
            return

        ball.commentary = commentary
        db.commit()

        message = {
            "type": "commentary",
            "ball_seq": ball.seq,
            "match_cycle": ball.match_cycle,
            "innings": ball.innings,
            "over": ball.over_number,
            "ball": ball.ball_number,
            "commentary": commentary
        }

        await manager.broadcast(MATCH_ID, message)

        print("AI Commentary:", commentary)

    except Exception as error:
        db.rollback()

        error_message = str(error).lower()

        if (
            "429" in error_message
            or "resource_exhausted" in error_message
            or "quota" in error_message
        ):
            ai_quota_blocked_until = (
                time.monotonic() + AI_QUOTA_COOLDOWN
            )

            print(
                "Gemini daily quota exceeded. "
                "AI commentary paused for 18 hours."
            )
        else:
            print("AI commentary error:", error)

        print("Keeping fallback commentary for this delivery.")

    finally:
        db.close()


async def simulate_balls():
    global last_ai_request_time
    global ai_quota_blocked_until
    global last_prediction_over
    global last_prediction_cycle
    global last_prediction_innings

    while True:
        db: Session = SessionLocal()

        try:
            last_ball = (
                db.query(Ball)
                .filter(Ball.match_id == MATCH_ID)
                .order_by(Ball.seq.desc())
                .first()
            )

            next_seq = last_ball.seq + 1 if last_ball else 1
            match_cycle = last_ball.match_cycle if last_ball else 1
            innings = last_ball.innings if last_ball else 1

            innings_balls = (
                db.query(Ball)
                .filter(
                    Ball.match_id == MATCH_ID,
                    Ball.match_cycle == match_cycle,
                    Ball.innings == innings
                )
                .order_by(Ball.seq.asc())
                .all()
            )

            legal_balls = sum(
                1 for ball in innings_balls if ball.is_legal
            )

            wickets = sum(
                1 for ball in innings_balls if ball.is_wicket
            )

            innings_completed = (
                legal_balls >= MAX_OVERS * 6
                or wickets >= MAX_WICKETS
            )

            if innings_completed:

                if innings == 1:
                    innings = 2

                    print(
                        f"Cycle {match_cycle}: "
                        "First innings completed. "
                        "Second innings started."
                    )

                    await manager.broadcast(MATCH_ID, {
                        "type": "innings_started",
                        "match_id": MATCH_ID,
                        "match_cycle": match_cycle,
                        "innings": 2
                    })

                else:
                    print(f"Cycle {match_cycle} completed!")

                    await manager.broadcast(MATCH_ID, {
                        "type": "match_completed",
                        "match_id": MATCH_ID,
                        "match_cycle": match_cycle
                    })

                    match_cycle += 1
                    innings = 1

                    print(
                        f"Starting new demo match cycle {match_cycle}"
                    )

                    await manager.broadcast(MATCH_ID, {
                        "type": "new_match_started",
                        "match_id": MATCH_ID,
                        "match_cycle": match_cycle
                    })

                legal_balls = 0
                wickets = 0

            over_number = legal_balls // 6
            ball_number = (legal_balls % 6) + 1

            # Check whether this over already has a saved delivery.
            over_started = (
                db.query(Ball.id)
                .filter(
                    Ball.match_id == MATCH_ID,
                    Ball.match_cycle == match_cycle,
                    Ball.innings == innings,
                    Ball.over_number == over_number
                )
                .first()
            ) is not None

            if (
                not over_started
                and (
                    last_prediction_cycle != match_cycle
                    or last_prediction_innings != innings
                    or last_prediction_over != over_number
                )
            ):
                open_prediction_window(
                    match_cycle,
                    innings,
                    over_number
                )

                await manager.broadcast(MATCH_ID, {
                    "type": "prediction_window",
                    "match_cycle": match_cycle,
                    "innings": innings,
                    "over": over_number,
                    "seconds": 10
                })

                print(
                    f"Prediction window open: "
                    f"Innings {innings}, Over {over_number}"
                )

                await asyncio.sleep(10)

                close_prediction_window()

                last_prediction_cycle = match_cycle
                last_prediction_innings = innings
                last_prediction_over = over_number

                print("Prediction window closed.")

            # Generate the next delivery using realistic probabilities.
            delivery_type = random.choices(
                ["normal", "wide", "no_ball"],
                weights=[94, 4, 2],
                k=1
            )[0]

            batsman_runs = 0
            extras = 0
            is_legal = True
            is_wicket = False
            wicket_type = None

            # Weighted batting outcomes.
            # Dot balls and singles are more common than boundaries.
            run_outcomes = [0, 1, 2, 3, 4, 6]
            run_weights = [32, 35, 12, 2, 15, 4]

            if delivery_type == "wide":
                extras = 1
                is_legal = False

            elif delivery_type == "no_ball":
                extras = 1
                is_legal = False

                batsman_runs = random.choices(
                    run_outcomes,
                    weights=run_weights,
                    k=1
                )[0]

            else:
                batsman_runs = random.choices(
                    run_outcomes,
                    weights=run_weights,
                    k=1
                )[0]

                # Generate wickets only on normal legal deliveries.
                if random.random() < 0.035:
                    is_wicket = True

                    wicket_type = random.choice(
                        ["bowled", "caught", "run_out", "lbw"]
                    )

                    # Bowled, caught and LBW dismissals
                    # do not score batsman runs.
                    if wicket_type in ["bowled", "caught", "lbw"]:
                        batsman_runs = 0

            total_runs = batsman_runs + extras

            commentary_data = {
                "innings": innings,
                "over": over_number,
                "ball": ball_number,
                "batsman_runs": batsman_runs,
                "extras": extras,
                "total_runs": total_runs,
                "is_wicket": is_wicket,
                "wicket_type": wicket_type
            }

            fallback_commentary = generate_fallback_commentary(
                commentary_data
            )

            new_ball = Ball(
                match_id=MATCH_ID,
                match_cycle=match_cycle,
                seq=next_seq,
                innings=innings,
                over_number=over_number,
                ball_number=ball_number,
                batsman_runs=batsman_runs,
                extras=extras,
                total_runs=total_runs,
                is_legal=is_legal,
                is_wicket=is_wicket,
                wicket_type=wicket_type,
                commentary=fallback_commentary
            )

            db.add(new_ball)
            db.commit()
            db.refresh(new_ball)

            ball_id = new_ball.id

            # Calculate the updated innings state after this delivery.
            updated_balls = (
                db.query(Ball)
                .filter(
                    Ball.match_id == MATCH_ID,
                    Ball.match_cycle == match_cycle,
                    Ball.innings == innings
                )
                .all()
            )

            updated_legal_balls = sum(
                1 for ball in updated_balls if ball.is_legal
            )

            updated_wickets = sum(
                1 for ball in updated_balls if ball.is_wicket
            )

            innings_completed = (
                updated_legal_balls >= MAX_OVERS * 6
                or updated_wickets >= MAX_WICKETS
            )

            # Score predictions after the over or innings completes.
            score_predictions(
                db,
                MATCH_ID,
                match_cycle,
                innings,
                over_number,
                innings_completed=innings_completed
            )

            message = {
                "type": "ball",
                "seq": new_ball.seq,
                "match_cycle": new_ball.match_cycle,
                "innings": new_ball.innings,
                "over": new_ball.over_number,
                "ball": new_ball.ball_number,
                "batsman_runs": new_ball.batsman_runs,
                "extras": new_ball.extras,
                "total_runs": new_ball.total_runs,
                "is_legal": new_ball.is_legal,
                "is_wicket": new_ball.is_wicket,
                "wicket_type": new_ball.wicket_type,
                "commentary": fallback_commentary
            }

            print("New delivery:", message)

            await manager.broadcast(MATCH_ID, message)

            # Control Gemini API usage.
            current_time = time.monotonic()

            if current_time < ai_quota_blocked_until:
                print("AI commentary paused due to Gemini quota.")

            elif (
                current_time - last_ai_request_time
                >= AI_COMMENTARY_INTERVAL
            ):
                last_ai_request_time = current_time

                asyncio.create_task(
                    generate_and_save_commentary(
                        commentary_data,
                        ball_id
                    )
                )

            else:
                print("Using fallback commentary.")

        except Exception as error:
            db.rollback()
            print("Simulator error:", error)

        finally:
            db.close()

        # Wait for either an admin trigger or the normal 3-second interval.
        try:
            await asyncio.wait_for(
                simulation_trigger.wait(),
                timeout=BALL_INTERVAL
            )

            print("Admin triggered an immediate delivery.")

        except asyncio.TimeoutError:
            pass

        finally:
            simulation_trigger.clear()
