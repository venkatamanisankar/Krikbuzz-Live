
from google import genai
from app.config import GEMINI_API_KEY


MODEL_NAME = "gemini-3.5-flash-lite"

client = (
    genai.Client(api_key=GEMINI_API_KEY)
    if GEMINI_API_KEY
    else None
)


def generate_ai_response(prompt: str) -> str:
    if client is None:
        raise RuntimeError("Gemini API key is not configured.")

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    if not response.text:
        raise RuntimeError("Gemini returned an empty response.")

    return response.text.strip()


def generate_commentary(ball_data: dict) -> str:
    prompt = f"""
    You are a professional cricket commentator.

    Generate one short, exciting and natural cricket commentary
    sentence for this delivery.

    Match details:
    Innings: {ball_data['innings']}
    Over: {ball_data['over']}
    Ball: {ball_data['ball']}
    Batsman runs: {ball_data['batsman_runs']}
    Extras: {ball_data['extras']}
    Total runs: {ball_data['total_runs']}
    Wicket: {ball_data['is_wicket']}
    Wicket type: {ball_data['wicket_type']}

    Rules:
    - Maximum 25 words.
    - Be realistic and cricket-focused.
    - If it is a wicket, describe the dismissal.
    - Do not invent player names or match details.
    - Do not invent shots, fielders or fielding events.
    - Use only the delivery information provided.
    - Return only the commentary sentence.
    """

    return generate_ai_response(prompt)


def generate_match_answer(question: str, match_context: dict) -> str:
    prompt = f"""
    You are Krikbuzz Live's cricket match assistant.

    Answer the fan's question using ONLY the match information below.

    MATCH DATA:
    {match_context}

    FAN QUESTION:
    {question}

    RULES:
    - Give a clear and simple answer.
    - Use only facts present in the supplied match data.
    - Never invent scores, players, statistics or events.
    - If the information is unavailable, clearly say:
      "Sorry, this information is not available in the current match data."
    - Do not pretend to know information that is missing.
    - Keep the answer concise.
    """

    return generate_ai_response(prompt)
