# AI Feature: Personalized Cake Message / Design Text Generator (template-based)

## Goal
Generate a personalized message for the cake inscription based on user inputs.

## Simple approach (deterministic templates)
- No LLM required.
- Use templates by:
  - event type
  - tone (sweet/funny/elegant)
  - whether user provided name and age

## What to build
### Backend
- New route: `POST /api/cake/inscription/generate`
  - Body: `{ event, name, age(optional), from_name(optional), tone(optional) }`
  - Returns: `{success:true, inscription:string, variants:[...optional]}`
- Template examples:
  - Birthday:
    - “Happy Birthday {name}! 🎂 May your day be filled with joy.”
  - Wedding:
    - “To {name} & {partner}! Forever love & blessings.”
  - Anniversary:
    - “Happy Anniversary {name}! Thank you for years of love.”

### Frontend
- Update `templates/customize.html` and/or `templates/cupcake-customize.html`:
  - Add fields:
    - Name, Age, From (optional), Tone dropdown
  - Add button: “Generate message”
  - When clicked, call API and fill the `message` box.

## Edge cases
- If name missing: use generic “Dear friend” / “Happy Birthday!”.
- If age missing: omit age clause.

## Files likely involved
- `routes/customize.py` (or `routes/api.py`)
- `templates/customize.html` / `templates/cupcake-customize.html`
- `static/js/customize.js`

