# Restore Website + Fix Wishlist in Customer Dashboard

## Progress Tracker

### Step 1: Fix templates/profile.html ✅
- [x] Remove duplicate `<a>` tags in Orders Modal
- [x] Update Wishlist Modal with actual cake cards (image, name, price, remove button)
- [x] Update Wishlist Tab Content with proper cake cards

### Step 2: Fix static/js/customer-dashboard.js ✅
- [x] Remove duplicate `const statusFilter` declaration
- [x] Fix API endpoint from `/auth/api/like/` to `/api/wishlist/update`
- [x] Add wishlist remove handler that syncs with server

### Step 3: Fix routes/auth.py ✅
- [x] In `profile()` route: fetch actual cake objects from `load_cakes()` matching liked IDs
- [x] Pass `liked_cakes_data` (full cake objects) to template
- [x] Fix success message grammar ("Item removed from wishlist")

### Step 4: Test & Verify ✅
- [x] Flask app starts without errors
- [x] Homepage loads (200 OK)
- [x] Login page loads (200 OK)
- [x] Profile page loads without 500 errors (200 OK)
- [x] Profile redirects to login when not authenticated (302 → 200)
- [x] Gallery page loads (200 OK)
- [x] GET `/api/wishlist` returns correct likes array
- [x] POST `/api/wishlist/update` correctly adds/removes items
- [x] Wishlist shows actual cake names, images, prices (not raw IDs)
- [x] Remove buttons present and sync with server
