# AI Feature: Recommendation Matcher (for gallery + customize)

## Goal
Provide “recommended cakes” based on event + taste preferences + (optional) wishlist signals.

## Simple approach (rules/scoring)
- Use existing `data/cakes_fixed.json` / `data/cakes.json` and the wishlist JSON.
- Add scoring for each cake:
  - Event match (birthday/wedding/anniversary/festival) based on tags.
  - Flavour match based on keywords in cake title/description.
  - Design-level preference match (if user chooses decoration complexity in customizer).
  - Wishlist signals: boost cakes similar to items the user liked.

## What to build
### Backend
- New API route: `GET /api/recommendations/simple`
  - Query params:
    - `event`
    - `flavour`
    - `style`
    - `budget` (optional)
    - `user_id` or read from session (if available)
  - Returns:
    - `recommendations: [{id,name,price,description,image,category,reason,score}]`
- Logic:
  - Load cakes JSON once (cache in memory using module-level var).
  - Tokenize query terms.
  - Score each cake with weighted sum.
  - Return top 6.

### Frontend
- On `templates/recommendations.html` (already exists):
  - Either render server-side `recommended_cakes` as today, OR
  - fetch recommendations client-side and re-render.

## Edge cases
- If event/flavour not given: show top trending/random.
- If user_id not available: use non-personalized scoring.

## Files likely involved
- `routes/api.py` or `routes/recommendations.py` (new)
- `templates/recommendations.html`
- possibly `routes/customer.py` or `routes/gallery.py`

