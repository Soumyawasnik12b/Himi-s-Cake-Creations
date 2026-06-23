# TODO_AI_FEATURES.md

## Goal
Implement 3 simple AI-like features and make them visible + working.

### 1) FAQ assistant (chat widget)
- [ ] Add backend endpoint to answer questions using keyword matching over `routes/faq.py` FAQ dataset.
- [ ] Add chat UI to `templates/faq.html`.
- [ ] Add JS to call the endpoint and render responses.
- [ ] Quick smoke test: visit `/faq` and ask a question.

### 2) Recommendations matcher integration
- [ ] Ensure `templates/recommendations.html` works by generating `recommended_cakes` on the backend.
- [ ] Add lightweight "People also liked" section on `templates/gallery.html` or cake detail page.
- [ ] Hook to JS to like/unlike and refresh section.
- [ ] Smoke test: open gallery/cake detail and see recommendations.

### 3) Personalized cake message generator
- [ ] Add backend endpoint to generate inscription message from inputs (event, name, from_name, tone).
- [ ] Add UI controls + button on `templates/customize.html` to fill message.
- [ ] Use existing `message` input.
- [ ] Smoke test: customize -> generate -> place order uses generated message.

