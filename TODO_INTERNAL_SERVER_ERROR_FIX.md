# Fix Internal Server Error (500) - Root Cause Analysis & Plan

## Information Gathered

`utils.load_cakes()` was updated to return a **flat list** instead of a dictionary keyed by category. The docstring explicitly says: *"Load ALL cakes as flat list - NO dict indexing, NO crashes"*.

However, several route files still treat the return value as a dictionary, causing `TypeError`, `AttributeError`, and `NameError` — all resulting in HTTP 500 Internal Server Error.

## Bugs Found

### 1. `routes/gallery.py` — TypeError on every gallery page
- `CAKES = utils.load_cakes()` → returns `list`
- Code does `CAKES['cupcakes']`, `CAKES.values()`, `CAKES.get(category, [])`, `CAKES.items()`
- **Affected routes:** `/custom-box`, `/cupcake-customize`, `/gallery`, `/cake/<cake_id>`

### 2. `routes/order.py` `save_order()` — TypeError when saving any order
- `cakes = load_cakes()` → returns `list`
- Code does `for category in cakes:` then `for cake in cakes[category]:`
- `cakes[category]` tries to index a list with a dict → **TypeError**

### 3. `routes/order.py` `order_summary()` cupcake_mix branch — NameError
- `order_data['mix_summary'] = ...` is executed **before** `order_data = {...}` is defined
- Causes `NameError: name 'order_data' is not defined`

### 4. `routes/auth.py` `recommendations()` — AttributeError
- `cakes = load_cakes()` → returns `list`
- Code does `for category, cake_list in cakes.items():`
- `list` has no `.items()` → **AttributeError**

### 5. `routes/__init__.py` — Missing export
- `orders_bp` is imported but **not included in `__all__`**
- Can cause import issues depending on how the package is consumed

## Plan

### ✅ Step 1: Fix `routes/gallery.py`
- Replaced dict-style access with list filtering using `cake.get('category')`
- Updated `custom_box()`, `cupcake_customize()`, `gallery()`, `cake_detail()`

### ✅ Step 2: Fix `routes/order.py` `save_order()`
- Replaced dict iteration with list iteration
- Matched cake by name/flavour directly from the flat list

### ✅ Step 3: Fix `routes/order.py` `order_summary()` cupcake_mix branch
- Computed `mix_summary` into a variable first, then included it in the `order_data` dict

### ✅ Step 4: Fix `routes/auth.py` `recommendations()`
- Replaced `cakes.items()` iteration with flat list iteration
- Used `cake.get('id')` for safe access

### ✅ Step 5: Fix `routes/__init__.py`
- Added `'orders_bp'` to `__all__`

### ✅ Step 6: Test
- Python syntax check passed on all modified files

## Dependent Files to Edit
- `routes/gallery.py`
- `routes/order.py`
- `routes/auth.py`
- `routes/__init__.py`

## Follow-up Steps
- Restart server: `python app.py`
- Test key pages: `/gallery`, `/custom-box`, `/recommendations`, place a cupcake mix order

