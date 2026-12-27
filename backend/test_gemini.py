
from google import genai
from app.config import GEMINI_API_KEY

if not GEMINI_API_KEY:
    print("ERROR: Gemini API key not found in .env")
else:
    try:
        client = genai.Client(api_key=GEMINI_API_KEY)

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents="Reply with exactly: Krikbuzz AI Connected"
        )

        print("SUCCESS:", response.text)

    except Exception as error:
        print("GEMINI ERROR:", error)
