# Profile Tracking Implementation Plan

## Goal
Make profile reflect real user activity:
- Orders list from data/orders.json (by phone match)
- Views from user.views dict
- Likes from user.likes list
- Most ordered computed from orders

## Current State
- Login creates user in data/users.json
- Orders saved to data/orders.json (phone field)
- Views/likes call api_view/api_like (session user_id)
- Profile shows empty data

## Plan

### 1. routes/order.py - `confirm_order()`
**Add**: After `save_order(order)`:
```python
from utils import load_users, save_users, get_user_by_phone
# After save_order:
uid, user = get_user_by_phone(order['phone'])
if uid:
  if 'orders' not in user:
    user['orders'] = []
  user['orders'].append({
    'order_id': order['order_id'],
    'date': order['order_date'],
    'status': order['order_status'],
    'total': order['total_price']
  })
  save_users(load_users())
```

### 2. utils.py - Add `update_most_ordered(user)`
```python
def update_most_ordered(user):
  orders = load_orders()
  cake_counts = {}
  for uid, order in orders.items():
    if order.get('phone') == user.get('phone'):
      if order.get('cake_name'):
        cake_counts[order['cake_name']] = cake_counts.get(order['cake_name'], 0) + 1
  user['most_ordered'] = list(cake_counts.keys())[:5]
```

### 3. routes/auth.py - `profile()` 
**Update**: Before render:
```python
update_most_ordered(user)
save_users(users)
```

### 4. Ensure views work
- api_view already increments user.views[cake_id]
- api_like toggles user.likes

## Steps to Implement
1. [ ] Edit routes/order.py
2. [x] Create utils.py update_most_ordered
3. [ ] Edit routes/auth.py profile()
4. [ ] Test: order → profile shows order + most_ordered
5. [ ] Cleanup debug prints

## Followup
- Test with phone 9131155097
- Run: login → order → profile refresh
