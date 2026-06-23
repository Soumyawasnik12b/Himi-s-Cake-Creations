"""
Wishlist API endpoints for Himis Cake Creations
Handles server-side wishlist persistence
"""

from flask import Blueprint, request, jsonify, session
import json
import os
from utils import auth_required

wishlist_bp = Blueprint('api_wishlist', __name__, url_prefix='/api/wishlist')

def load_wishlist():
    """Load user wishlist from JSON"""
    try:
        with open('data/wishlist.json', 'r') as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except:
        return {}

def save_wishlist(wishlist_data):
    """Save wishlist to JSON"""
    os.makedirs('data', exist_ok=True)
    with open('data/wishlist.json', 'w') as f:
        json.dump(wishlist_data, f, indent=2)

@wishlist_bp.route('/', methods=['GET'])
@auth_required
def get_wishlist():
    """Get current user's wishlist"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': 'Unauthorized', 'likes': []}), 401
    
    wishlist_data = load_wishlist()
    user_wishlist = wishlist_data.get(str(user_id), [])
    if not user_wishlist:
        from utils import load_users
        user = load_users().get(str(user_id), {})
        user_wishlist = user.get('likes', [])
    
    return jsonify({
        'success': True, 
        'likes': user_wishlist,
        'count': len(user_wishlist)
    })

@wishlist_bp.route('/update', methods=['POST'])
@auth_required
def update_wishlist():
    """Add/remove cake from wishlist"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    
    data = request.get_json(silent=True) or {}
    cake_id = str(data.get('cake_id', '')).strip()
    action = data.get('action')  # 'add' or 'remove'
    
    if not cake_id:
        return jsonify({'success': False, 'message': 'Missing cake_id'}), 400
    
    wishlist_data = load_wishlist()
    user_wishlist = wishlist_data.get(str(user_id), [])
    
    if action == 'add':
        if cake_id not in user_wishlist:
            user_wishlist.append(cake_id)
    elif action == 'remove':
        user_wishlist = [id for id in user_wishlist if id != cake_id]
    else:
        return jsonify({'success': False, 'message': 'Invalid action'}), 400
    
    wishlist_data[str(user_id)] = user_wishlist
    save_wishlist(wishlist_data)

    from utils import load_users, save_users
    users = load_users()
    user = users.get(str(user_id))
    if user is not None:
        user['likes'] = user_wishlist
        users[str(user_id)] = user
        save_users(users)
    
    return jsonify({
        'success': True,
        'action': action,
        'likes': user_wishlist,
        'count': len(user_wishlist)
    })

@wishlist_bp.route('/clear', methods=['POST'])
@auth_required
def clear_wishlist():
    """Clear entire wishlist"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    
    wishlist_data = load_wishlist()
    wishlist_data[str(user_id)] = []
    save_wishlist(wishlist_data)

    from utils import load_users, save_users
    users = load_users()
    user = users.get(str(user_id))
    if user is not None:
        user['likes'] = []
        users[str(user_id)] = user
        save_users(users)
    
    return jsonify({'success': True, 'likes': [], 'count': 0})

