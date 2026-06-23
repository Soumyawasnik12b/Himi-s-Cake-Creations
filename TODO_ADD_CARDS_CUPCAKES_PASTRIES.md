# TODO: Add Cards to Premium Pastries and Cupcakes Page

## Plan
- [x] Step 1: Add 8 new cupcake items to data/cakes.json (c13-c20)
- [x] Step 2: Add 4 new pastry items to data/cakes.json (p9-p12)
- [x] Step 3: Validate JSON syntax
- [x] Step 4: Fix gallery.py caching — reload cakes on every request
- [x] Step 5: Add static promo cards + empty-state fallback to custom-box.html
- [x] Step 6: Mark complete

## Result
- Valid JSON confirmed
- Cupcakes: 12 → **20 cards** (+8)
- Pastries: 8 → **12 cards** (+4)
- Gallery routes now reload JSON fresh on every request (no server restart needed)
- Template has static promo cards + empty-state fallback for resilience

