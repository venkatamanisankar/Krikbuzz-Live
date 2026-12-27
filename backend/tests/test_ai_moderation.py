from app.chat_routes import moderate_message
from fastapi import HTTPException

print("Testing AI chat moderation...")

test_messages = [
    "Great match! India is playing well.",
    "What a fantastic six!"
]

for message in test_messages:
    try:
        result = moderate_message(message)
        print(f"Message: {message}")
        print(f"Result: {'SAFE' if result else 'UNSAFE'}")
    except HTTPException as error:
        print(f"Moderation error: HTTP {error.status_code}")
        print(error.detail)

