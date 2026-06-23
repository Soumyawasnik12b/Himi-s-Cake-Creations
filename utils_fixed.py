"""
Utility functions for Himi's Cake Creations - FIXED for cakes[category] TypeError
"""

import os
import json
import random
from flask import session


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
    """Load elite cakes data from JSON with validation - always returns dict{category: [cakes]}"""
    try:
        with open('data/cakes.json', 'r') as f:
            cakes = json.load(f)
        
        # Ensure dict structure - convert flat list if needed
        if isinstance(cakes, list):
            print("WARNING: cakes.json was flat list, converting to dict structure")
            cakes_dict = {
                'birthday': [], 'wedding': [], 'anniversary': [],
                'festive': [], 'cupcakes': [], 'pastries': []
            }
            for cake in cakes:
                cat = cake.get('category', 'birthday')
                if cat in cakes_dict:
                    cakes_dict[cat].append(cake)
            cakes = cakes_dict
        
        # Validate/ensure pack_size for cupcakes/pastries
        if isinstance(cakes, dict):
            for category in cakes:
                category_cakes = cakes.get(category, [])
                if isinstance(category_cakes, list):
                    for cake in category_cakes:
                        if category in ['cupcakes', 'pastries'] and 'pack_size' not in cake:
                            cake['pack_size'] = 12 if category == 'cupcakes' else 10
        
        return cakes
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"CAKES LOAD ERROR: {e}")
        # Fallback to default structure
        return {
            'birthday': [], 'wedding': [], 'anniversary': [], 
            'festive': [], 'cupcakes': [], 'pastries': []
        }


def get_cakes_by_category(cakes, category):
    """Get cakes filtered by category - safe fallback to list filter"""
    try:
        if isinstance(cakes, dict):
            category_cakes = cakes.get(category, [])
            if isinstance(category_cakes, list):
                return category_cakes
        
        # Fallback: filter flat list by cake['category']
        if isinstance(cakes, list):
            return [cake for cake in cakes if cake.get('category') == category]
        
        print(f"CAKES FILTER ERROR: invalid type {type(cakes)} for category '{category}'")
        return []
    except Exception as e:
        print(f"CAKES FILTER EXCEPTION: {e}, type={type(cakes)}, category={category}")
        return []


def format_price(price):
    """Format price with INR symbol"""
    return f"₹{price:,}"


def get_pack_size(category, cake):
    """Get pack size for quantity items"""
    if category in ['cupcakes', 'pastries']:
        return cake.get('pack_size', 12 if category == 'cupcakes' else 10)
    return None


def validate_phone(phone):
    """Validate Indian phone number"""
    phone = phone.replace(' ', '').replace('-', '')
    if len(phone) == 10 and phone.isdigit():
        return True
    if phone.startswith('+91') and len(phone) == 13 and phone[3:].isdigit():
        return True
    return False


def load_users():
    """Load user data from JSON"""
    try:
        with open('data/users.json', 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def save_users(users):
    """Save user data to JSON"""
    os.makedirs('data', exist_ok=True)
    with open('data/users.json', 'w') as f:
        json.dump(users, f, indent=2, default=str)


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
    """Validate OTP (session-based) - no del (handled in route), expiry checked before"""
    session_key = 'otp_' + phone
    if session_key in session and session[session_key] == str(otp):
        return True
    return False



def load_orders():
    """Load orders data"""
    try:
        with open('data/orders.json', 'r') as f:
            return json.load(f)
    except:
        return {}

def update_most_ordered(user):
    """Compute most ordered cakes for user"""
    orders_data = load_orders()
    cake_counts = {}
    for oid, order in orders_data.items():
        if order.get('phone', '').lstrip('0') == user.get('phone'):
            cake_name = order.get('cake_name') or order.get('cake_type', 'Custom')
            cake_counts[cake_name] = cake_counts.get(cake_name, 0) + 1
    user['most_ordered'] = sorted(cake_counts.items(), key=lambda x: x[1], reverse=True)[:5]

from werkzeug.utils import secure_filename
import os

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB

def allowed_file(filename):
    """Check if file extension allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def save_cake_image(image, filename):
    """Save cake image to static/images/ - safe cakes access"""
    os.makedirs('static/images', exist_ok=True)
    
    filepath = os.path.join('static/images', filename)
    
    # Check size
    image.seek(0, os.SEEK_END)
    size = image.tell()
    image.seek(0)
    
    if size > MAX_FILE_SIZE:
        return f"❌ {filename}: File too large (max 5MB)"
    
    # Save file
    image.save(filepath)
    
    # Verify cakes.json has matching entry - SAFE ACCESS
    try:
        cakes = load_cakes()
        found = False
        if isinstance(cakes, dict):
            for category in cakes:
                category_cakes = cakes.get(category, [])
                for cake in category_cakes:
                    if cake.get('image') == filename:
                        found = True
                        break
                if found:
                    break
    except Exception as e:
        print(f"CAKES VERIFY ERROR: {e}")
        found = False
    
    status = "✅" if found else "⚠️ (no cakes.json match)"
    return f"{status} {filename} saved to static/images/"


def generate_receipt_text(order):
    """Generate receipt text for order"""
    text = f"""
╔══════════════════════════════════════╗
║   HIMI'S CAKE CREATIONS             ║
╚══════════════════════════════════════╝

Order ID: {order.get('order_id')}
Date: {order.get('order_date')}

CUSTOMER DETAILS
─────────────────
Name: {order.get('customer_name')}
Phone: {order.get('phone')}
Address: {order.get('address')}

ORDER DETAILS
─────────────
"""
    
    if order.get('order_type') == 'custom':
        text += f"Cake Type: {order.get('cake_type')}\n"
        text += f"Flavour: {order.get('flavour')}\n"
        text += f"Size: {order.get('size')} Pound\n"
        text += f"Design: {order.get('design_level')}\n"
    else:
        text += f"Item: {order.get('cake_name')}\n"
        text += f"Category: {order.get('category')}\n"
    
    text += f"""
PRICE BREAKUP
─────────────
Cake Price: ₹{order.get('cake_price', 0)}
Delivery: ₹{order.get('delivery_charge', 0)}
─────────────────
TOTAL: ₹{order.get('total_price', 0)}

Payment: {order.get('payment_status', 'Pending')}
Status: {order.get('order_status', 'Received')}

Thank you for your order!
"""
    return text

