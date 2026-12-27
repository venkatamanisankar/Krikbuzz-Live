# Krikbuzz Live - AI Usage Log

## 1. AI Provider
Google Gemini API

## 2. AI-Powered Features

### AI Commentary
- Generates short cricket commentary.
- Uses delivery information such as runs, wickets, overs and extras.
- Restricts commentary to supplied match information.

### Ask the Match
- Answers cricket-related questions.
- Uses available match context.
- Avoids inventing unavailable match information.

## 3. Features Without External AI Calls

### Fan Chat Moderation
- Uses local keyword-based moderation.
- Does not call Gemini for individual chat messages.
- Applies rate limiting.
- Stores approved messages in PostgreSQL.

## 4. API Usage Management

AI requests are made when commentary or Ask the Match requires them.

The application does not currently implement a centralized daily API request counter.

Gemini usage depends on the configured model, API quota and provider rate limits.

## 5. Quota Considerations

- Avoid unnecessary AI requests.
- Use local moderation for Fan Chat.
- Monitor Gemini usage through Google AI Studio.
- Use fallback behaviour when implemented and when AI is unavailable.

Usage monitoring:
https://aistudio.google.com/usage

## 6. AI Limitations

- AI responses may occasionally be inaccurate.
- Commentary depends on supplied delivery information.
- Ask the Match depends on available match context.
- External API availability and quota can affect AI features.
- Local keyword moderation is not comprehensive content moderation.

## 7. Transparency

Gemini is used for AI commentary and Ask the Match.

Fan Chat moderation operates locally and does not consume Gemini API requests.

No centralized daily quota enforcement or complete AI request audit system is currently implemented.
