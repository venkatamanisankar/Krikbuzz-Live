from app.chat_routes import check_rate_limit
from fastapi import HTTPException

user_id = 99999

print("Testing chat rate limit...")
print("Allowed messages: 5 within 10 seconds")

for number in range(1, 7):
    try:
        check_rate_limit(user_id)
        print(f"Message {number}: ALLOWED")
    except HTTPException as error:
        print(f"Message {number}: REJECTED")
        print(f"HTTP Status: {error.status_code}")
        print(f"Detail: {error.detail}")

