
def calculate_score(balls):
    runs = 0
    wickets = 0
    legal_balls = 0

    for ball in balls:
        runs += ball.total_runs

        if ball.is_wicket:
            wickets += 1

        if ball.is_legal:
            legal_balls += 1

    completed_overs = legal_balls // 6
    remaining_balls = legal_balls % 6

    overs = f"{completed_overs}.{remaining_balls}"

    if legal_balls > 0:
        run_rate = round(runs / (legal_balls / 6), 2)
    else:
        run_rate = 0.0

    return {
        "runs": runs,
        "wickets": wickets,
        "overs": overs,
        "legal_balls": legal_balls,
        "run_rate": run_rate
    }
