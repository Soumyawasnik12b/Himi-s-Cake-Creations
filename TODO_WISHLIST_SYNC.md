# Wishlist Sync Fix - TODO

## Problem
Gallery wishlist stores items in localStorage only, but customer dashboard reads from server-side user data (`data/users.json`). No sync exists between them.

## Plan
- [x] Step 1: Add `/api/wishlist/update` endpoint to `routes/auth.py`
- [x] Step 2: Modify `static/js/gallery-wishlist.js` to sync with server when logged in
- [x] Step 3: Update `templates/gallery.html` to expose login state to JS
- [ ] Step 4: Test the complete flow


## Files to Edit
1. `routes/auth.py`
2. `static/js/gallery-wishlist.js`
3. `templates/gallery.html`
