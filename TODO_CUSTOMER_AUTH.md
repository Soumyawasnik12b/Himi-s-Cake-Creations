# Customer Login/Profile System - Premium Tracking

## Steps:
- [x] 1. Create TODO_CUSTOMER_AUTH.md
- [x] 2. utils.py: Add load_users/save_users helpers, data/users.json
- [x] 3. routes/auth.py: login/signup/profile/like/otp_sms blueprint
- [x] 4. app.py: Register auth_bp
- [x] 5. templates/base.html: Navbar login/profile dropdown
- [x] 6. templates/login.html, profile.html: Premium OTP UI
- [x] 7. Integrate order.py: user-linked orders
- [x] 8. Test login/profile/recs/order tracking (server reloaded OK)
- [x] 9. Complete

✅ Premium customer auth complete!

**Test:**
1. Go to site → Login button → Enter phone → Send OTP (console SMS)
2. Enter OTP → Profile dashboard with stats/orders/recs
3. Navbar shows profile dropdown when logged in
4. Orders linked to phone
5. Like/view tracking works
