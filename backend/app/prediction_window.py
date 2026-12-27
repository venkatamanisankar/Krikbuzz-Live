import time

window_open = False
window_match_cycle = None
window_innings = None
window_over = None
window_closes_at = 0.0


def open_prediction_window(match_cycle: int, innings: int, over: int):
    global window_open
    global window_match_cycle
    global window_innings
    global window_over
    global window_closes_at

    window_match_cycle = match_cycle
    window_innings = innings
    window_over = over
    window_closes_at = time.time() + 10
    window_open = True


def close_prediction_window():
    global window_open
    window_open = False


def is_prediction_open(match_cycle: int, innings: int, over: int) -> bool:
    if not window_open:
        return False

    if time.time() >= window_closes_at:
        return False

    return (
        window_match_cycle == match_cycle
        and window_innings == innings
        and window_over == over
    )


def get_prediction_window():
    remaining = max(0, int(window_closes_at - time.time()))

    return {
        "is_open": window_open and remaining > 0,
        "match_cycle": window_match_cycle,
        "innings": window_innings,
        "over": window_over,
        "seconds_remaining": remaining
    }
