from app.simulator import generate_fallback_commentary

test_cases = [
    {
        "name": "Wicket",
        "data": {
            "total_runs": 0, "batsman_runs": 0, "extras": 0,
            "is_wicket": True, "wicket_type": "caught"
        }
    },
    {
        "name": "Four",
        "data": {
            "total_runs": 4, "batsman_runs": 4, "extras": 0,
            "is_wicket": False, "wicket_type": None
        }
    },
    {
        "name": "Dot ball",
        "data": {
            "total_runs": 0, "batsman_runs": 0, "extras": 0,
            "is_wicket": False, "wicket_type": None
        }
    }
]

for test in test_cases:
    print(f"\n{test['name']}:")
    print(generate_fallback_commentary(test["data"]))

