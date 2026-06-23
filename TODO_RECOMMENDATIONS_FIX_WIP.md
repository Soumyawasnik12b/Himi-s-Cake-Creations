# TODO_RECOMMENDATIONS_FIX_WIP

- [ ] 1) Identify which page shows “Failed to load recommendations” and whether it includes `static/js/ai_recommendations_widget.js` + the expected DOM root.
- [ ] 2) Make recommendations UI robust by rendering server-side fallback OR by ensuring the widget mounts with correct `data-*` attributes.
- [ ] 3) Update `static/js/ai_recommendations_widget.js` to log HTTP/JSON errors clearly to console for faster verification.
- [ ] 4) Verify `/api/ai/recommendations/simple` returns `success:true`.
- [ ] 5) End-to-end verify the UI no longer shows the failure message.
