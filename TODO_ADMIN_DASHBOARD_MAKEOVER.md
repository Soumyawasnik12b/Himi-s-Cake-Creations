# Admin Dashboard Full Makeover (Rich + Minimal)

## Goal
Make the admin dashboard look more rich and minimal while ensuring all existing functionality keeps working.

## Plan
1. Inventory current dashboard stack (templates/admin/* + static/css/admin-theme.css + static/js/admin-dashboard.js + routes/admin.py)
2. Use `templates/admin/dashboard_final.html` as the primary UI baseline.
3. Create/adjust shared CSS variables (gold/cream palette, spacing, shadows) in `static/css/admin-theme.css`.
4. Clean up `dashboard_final.html` UI structure to reduce duplication and ensure:
   - sidebar toggle works
   - dark mode works
   - chart init works only when canvases exist
   - search/filter works
   - bulk actions show/hide works
5. Ensure status badge classes match server data.
6. Align `admin/orders.html`, `admin/inventory.html`, `admin/order_detail.html` styling with the new theme.
7. Run quick manual test: login → dashboard → all orders → update status → delete order.

## Progress
- [x] Step 1 (analysis + baseline inventory)
- [x] Step 2 (primary baseline decisions + edit scope)
- [x] Step 3 (theme CSS cleanup/variables)
- [x] Step 4 (dashboard_final.html refactor)
- [x] Step 5 (JS/CSS compatibility checks) (fixed template syntax issues during test)
- [ ] Step 6 (align other admin pages)
- [ ] Step 7 (manual test)


