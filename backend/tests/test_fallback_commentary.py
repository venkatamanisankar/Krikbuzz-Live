from app.simulator import generate_fallback_commentary

test_ball = {
    "total_runs": 6,
    "batsman_runs": 6,
    "extras": 0,
    "is_wicket": False,
    "wicket_type": None
}

result = generate_fallback_commentary(test_ball)

print("Fallback commentary test:")
print(result)
