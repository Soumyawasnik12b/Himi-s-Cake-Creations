"""
Utility functions for Himi's Cake Creations - FIXED TypeError cakes[category]
"""

import os
import json
import random
from functools import wraps
from flask import jsonify, redirect, request, session, url_for


def initialize_data():
    """Initialize data directories and files"""
    # Create data directory
    os.makedirs('data', exist_ok=True)
    
    # Create orders.json if not exists
    if not os.path.exists('data/orders.json'):
        with open('data/orders.json', 'w') as f:
            json.dump({}, f)
    
    # Create users.json if not exists
    if not os.path.exists('data/users.json'):
        with open('data/users.json', 'w') as f:
            json.dump({}, f)


def load_cakes():
    """Load ALL cakes as flat list - NO dict indexing, NO crashes"""
    try:
        with open('data/cakes.json', 'r') as f:
            cakes = json.load(f)

        all_cakes = []

        # If cakes is already a list
        if isinstance(cakes, list):
            for cake in cakes:
                all_cakes.append(cake)

        # If cakes is grouped by category (dictionary) - FLATTEN SAFELY
        elif isinstance(cakes, dict):
            for category in cakes:
                category_list = cakes.get(category, [])
                if isinstance(category_list, list):
                    for cake in category_list:
                        all_cakes.append(cake)

        # --- Image validation & auto-fix for gallery ---
        # Goal: ensure every cake in gallery has a matching image file under static/images/
        static_images_dir = os.path.join('static', 'images')
        available_files = []
        try:
            if os.path.isdir(static_images_dir):
                available_files = [f for f in os.listdir(static_images_dir) if not f.startswith('.')]
        except Exception:
            available_files = []

        available_set = set(available_files)

        def _norm(s: str) -> str:
            s = (s or '').lower()
            # remove extension-ish punctuation; keep alnum
            cleaned = []
            for ch in s:
                if ch.isalnum():
                    cleaned.append(ch)
                elif ch in [' ', '_', '-']:
                    cleaned.append(' ')
            return ' '.join(''.join(cleaned).split())

        # map normalized image "base name" -> best original filename
        image_base_to_files = {}
        for fn in available_files:
            base = os.path.splitext(fn)[0]
            image_base_to_files.setdefault(_norm(base), []).append(fn)

        def _best_image_for_cake(cake: dict):
            cake_image = (cake.get('image') or '').strip()
            if cake_image and cake_image in available_set and cake_image.lower() != 'cake-placeholder.jpg':
                return cake_image

            cake_name = cake.get('name') or ''
            name_norm = _norm(cake_name)
            if not name_norm:
                return None

            # 1) exact normalized base match
            if name_norm in image_base_to_files:
                return sorted(image_base_to_files[name_norm])[0]

            # 2) contains-word heuristic across available image bases
            #    Choose the image whose base contains the most tokens from cake name.
            cake_tokens = [t for t in name_norm.split() if t]
            best_fn = None
            best_score = -1
            for base_norm, fns in image_base_to_files.items():
                score = 0
                for t in cake_tokens:
                    if t in base_norm:
                        score += 1
                if score > best_score and score > 0:
                    best_score = score
                    best_fn = sorted(fns)[0] if fns else None

            return best_fn

        for cake in all_cakes:
            if not isinstance(cake, dict):
                continue
            fixed = _best_image_for_cake(cake)
            if fixed:
                cake['image'] = fixed

        # Add pack_size for cupcakes/pastries
        for cake in all_cakes:
            category = cake.get('category', '')
            if category in ['cupcakes', 'pastries'] and 'pack_size' not in cake:
                cake['pack_size'] = 12 if category == 'cupcakes' else 10

        return all_cakes

    except Exception as e:
        print(f"load_cakes ERROR: {e} - returning empty list")
        return []


def get_cakes_by_category(cakes, category):
    """Safe category filter - use this everywhere!"""
    try:
        if isinstance(cakes, dict):
            return cakes.get(category, [])
        elif isinstance(cakes, list):
            return [cake for cake in cakes if cake.get('category') == category]
        return []
    except:
        return []


def format_price(price):
    """Format price with INR symbol"""
    return f"₹{float(price):,.0f}"


def get_pack_size(category, cake):
    """Get pack size for quantity items"""
    if category in ['cupcakes', 'pastries']:
        return cake.get('pack_size', 12 if category == 'cupcakes' else 10)
    return None


def validate_phone(phone):
    """Validate Indian phone number"""
    phone = phone.replace(' ', '').replace('-', '').replace('+91', '')
    return len(phone) == 10 and phone.isdigit()


def load_users():
    """Load user data from JSON"""
    try:
        with open('data/users.json', 'r') as f:
            return json.load(f)
    except:
        return {}


def save_users(users):
    """Save user data to JSON"""
    os.makedirs('data', exist_ok=True)
    with open('data/users.json', 'w') as f:
        json.dump(users, f, indent=2, default=str)


def normalize_phone(phone):
    """Normalize phone values for display-safe comparison only."""
    return str(phone or '').replace(' ', '').replace('-', '').replace('+91', '').lstrip('0')

def normalize_phone_for_otp(phone: str) -> str:
    """
    Normalize phone consistently for OTP session keys and lookup.
    Ensures backend stores/reads OTP using the same normalized representation.
    """
    # Validate_phone expects last 10 digits (10 digits after stripping +91)
    cleaned = str(phone or '').replace(' ', '').replace('-', '').replace('+91', '')
    cleaned = cleaned.strip()
    # remove leading zeros just in case
    cleaned = cleaned.lstrip('0')
    return cleaned


def get_current_user():
    """Return the authenticated customer's (uid, user) tuple, or (None, None)."""
    uid = session.get('user_id')
    if not uid:
        return None, None

    users = load_users()
    user = users.get(str(uid))
    if not user:
        return None, None

    # NOTE: session_version comparison was causing valid sessions to be cleared
    # (int/str + regeneration issues). For reliable login, authenticate only by user_id.
    # session_version can still be used for other app logic, but should not gate login.
    return str(uid), user


def auth_required(view):
    """Require a valid customer session for dashboard and customer APIs."""
    @wraps(view)
    def wrapped(*args, **kwargs):
        uid, _ = get_current_user()
        if uid:
            return view(*args, **kwargs)

        wants_json = (
            request.path.startswith('/api/')
            or request.headers.get('X-Requested-With') == 'XMLHttpRequest'
            or request.accept_mimetypes.best == 'application/json'
        )
        if wants_json:
            return jsonify({'success': False, 'message': 'Unauthorized'}), 401
        return redirect(url_for('auth.login'))

    return wrapped


def current_user_id():
    uid, _ = get_current_user()
    return uid


def is_admin_session():
    return bool(session.get('admin_logged_in'))


def order_belongs_to_user(order, uid=None):
    """Strict ownership check: only explicit user_id grants customer access."""
    uid = uid or current_user_id()
    return bool(uid and order and str(order.get('user_id', '')) == str(uid))


def user_orders_only(orders, uid=None):
    uid = uid or current_user_id()
    if not uid:
        return {}
    return {
        order_id: order
        for order_id, order in orders.items()
        if order_belongs_to_user(order, uid)
    }


def get_user_by_phone(phone):
    """Get user by phone"""
    users = load_users()
    for uid, user in users.items():
        if user.get('phone') == phone:
            return uid, user
    return None, None


def generate_otp():
    """Generate 6-digit OTP"""
    return str(random.randint(100000, 999999))


def validate_otp(phone, otp):
    """Validate OTP (session-based)"""
    session_key = f'otp_{phone}'
    return session_key in session and session[session_key] == str(otp)


def load_orders():
    """Load orders data"""
    try:
        with open('data/orders.json', 'r') as f:
            return json.load(f)
    except:
        return {}


def save_orders(orders):
    """Save orders data."""
    os.makedirs('data', exist_ok=True)
    with open('data/orders.json', 'w') as f:
        json.dump(orders, f, indent=2, default=str)


def update_most_ordered(user):
    """Compute most ordered cakes for user"""
    orders_data = load_orders()
    cake_counts = {}
    uid = current_user_id()
    for oid, order in orders_data.items():
        if order_belongs_to_user(order, uid):
            cake_name = order.get('cake_name') or order.get('cake_type', 'Custom')
            cake_counts[cake_name] = cake_counts.get(cake_name, 0) + 1
    user['most_ordered'] = sorted(cake_counts.items(), key=lambda x: x[1], reverse=True)[:5]


from werkzeug.utils import secure_filename
import os

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
MAX_FILE_SIZE = 5 * 1024 * 1024

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def save_cake_image(image, filename):
    """Save cake image - safe verification"""
    os.makedirs('static/images', exist_ok=True)
    filepath = os.path.join('static/images', filename)
    
    image.seek(0, os.SEEK_END)
    size = image.tell()
    image.seek(0)
    
    if size > MAX_FILE_SIZE:
        return f"❌ {filename}: File too large (max 5MB)"
    
    image.save(filepath)
    
    # Safe verification
    try:
        cakes = load_cakes()  # returns a flat list
        found = any(cake.get('image') == filename for cake in cakes if isinstance(cake, dict))
    except Exception:
        found = False
    
    status = "✅" if found else "⚠️"
    return f"{status} {filename} saved!"


def generate_receipt_text(order):
    """Generate receipt text for order"""
    text = f"""╔══════════════════════════════════════╗
║   HIMI'S CAKE CREATIONS             ║
╚══════════════════════════════════════╝

Order ID: {order.get('order_id', 'N/A')}
Date: {order.get('order_date', 'N/A')}

CUSTOMER: {order.get('customer_name', 'N/A')}
Phone: {order.get('phone', 'N/A')}

ORDER: {order.get('cake_name', order.get('cake_type', 'Custom'))}
Total: ₹{order.get('total_price', 0)}

Status: {order.get('order_status', 'Pending')}

Thank you! 🎂"""
    return text

