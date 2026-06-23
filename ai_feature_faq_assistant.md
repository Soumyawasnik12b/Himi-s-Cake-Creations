# AI Feature: FAQ Assistant (simple retrieval)

## Goal
Add a chat-like assistant on `/faq` (or `/contact`) that answers common customer questions.

## Simple approach (no LLM)
- Reuse the FAQ dataset already defined in `routes/faq.py`.
- Use server-side keyword matching:
  - Normalize question text (lowercase, strip punctuation).
  - Compute overlap score between user message and each FAQ question/keywords.
  - Return the top 1–2 answers.

## What to build
### Backend
- New route: `GET /api/faq/answer?message=...`
  - Returns: `{success:true, answer:string, matched_question:string}`
- Implementation details:
  - Keep a list of `{question, answer}` in the route module.
  - Scoring:
    - tokenize by words
    - score = (# shared tokens) / (# user tokens)
    - also boost if keyword in user message.

### Frontend
- Update `templates/faq.html`:
  - Add a floating chat widget (input + send button + message area).
- Add a small JS (can be inline for now):
  - POST/GET `/api/faq/answer` with the user text.
  - Render assistant answer.

## Edge cases
- If score is below threshold, return the FAQ default: “Could you tell us more about occasion, order id, delivery location, etc.?”

## Files likely involved
- `routes/faq.py`
- `templates/faq.html`
- optionally `static/js/*.js`

## Success criteria
- User can type a question and get a correct FAQ answer within ~300–700ms.

