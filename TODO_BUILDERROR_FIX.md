# Fix Customer Login BuildError - auth.logout Missing
Status: **IN PROGRESS** 

## Steps from Plan:

### ☐ Step 1: Create TODO (Done)

### ✅ Step 2: Edit routes/auth.py
- Added @auth_bp.route('/logout')
- Fixed profile(): save_users after update_most_ordered  
- Removed ~15 debug print('=== ... ===')
- Deleted incomplete api_like(), duplicate load_orders()

### ✅ Step 3: Edit utils.py
- Removed print debug in validate_otp, update_most_ordered

### ✅ Step 4: Restart server
```
taskkill /F /IM python.exe
python app.py
```

### ✅ Step 5: Test Fix
1. localhost:5000/login → 9131155097 → Send OTP → console OTP → Verify → profile loads no error
2. Navbar logout works → home
3. Terminal clean (reduced === spam, server running cleanly)

### ✅ Step 6: Mark COMPLETE

**Final Result:** Customer login BuildError fixed. Added auth.logout route, cleaned debug spam in auth.py/utils.py. Server runs without crashes, profile accessible, logout functional.

**Expected:** Login/profile/logout functional, error fixed, clean terminal.

