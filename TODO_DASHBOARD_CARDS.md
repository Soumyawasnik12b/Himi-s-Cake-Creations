# TODO: Fix Dashboard Stats Cards [0/4] 

## Current Issues:
1. **Total Orders** card: Static count `{{ orders|length }}`, click → needs **full order list/modal** with details
2. **Total Spent** card: Static sum, click → **price breakdown**, link to orders
3. **Wishlist** card: Mock `{{ user.likes|length }}` + placeholders, click → **real liked cakes** grid
4. **Member Since**: Static, fine

## Plan:
- [ ] 1. Read utils.py for load_orders logic, auth.py profile route data
- [ ] 2. Update templates/profile.html: Make cards clickable modals/popovers with real data
- [ ] 3. Add API endpoint `/auth/api/dashboard_data` for dynamic likes/orders (AJAX load)
- [ ] 4. JS customer-dashboard.js: Modal handlers, like API integration for real wishlist
- [ ] 5. utils.py: Add `get_user_orders(user_phone)` helper
- [ ] 6. Test with test user data

## Details:
**Total Orders Modal**: List all orders w/ ID, date, status, total, track/reorder buttons
**Total Spent Breakdown**: Items sum table → \"View All Orders\"
**Wishlist**: Real cakes from user.likes[] matching cakes.json, images/buttons
Server running - test live.

Files: profile.html, customer-dashboard.js, auth.py API, utils.py helpers
