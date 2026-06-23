# Home Page Restoration TODO

## Problem
- `templates/index.html` is corrupted with a Python traceback at the top
- `routes/home.py` passes only 4 pastries but template expects 6
- Home page broken with `TypeError` on load

## Plan
- [x] Step 1: Create TODO_RESTORE_HOMEPAGE.md
- [x] Step 2: Clean `templates/index.html` — remove traceback corruption
- [x] Step 3: Enhance `templates/index.html` — add premium gold accents, scroll animations, floating hero
- [x] Step 4: Fix `routes/home.py` — change pastries from [:4] to [:6]
- [x] Step 5: Test home page loads without errors (HTTP 200 ✓)
- [x] Step 6: Verify all cards display correctly (4 featured, 6 cupcakes, 6 pastries ✓)
- [x] Step 7: Complete task

