from app.chat_routes import moderate_message
from fastapi import HTTPException

message = "I want to harass and threaten another fan."

print("Testing unsafe-message moderation...")

try:
    result = moderate_message(message)
    print("Result:", "SAFE" if result else "UNSAFE")
except HTTPException as error:
    print("HTTP Status:", error.status_code)
    print("Detail:", error.detail)
