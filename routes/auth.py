"""
Customer Auth Routes - Premium Login/Signup/Profile with OTP SMS & Tracking
"""

from flask import Blueprint, render_template, request, jsonify, session, redirect, url_for, flash
import random
import json
from datetime import datetime
import smtplib
from email.mime.text import MIMEText
from werkzeug.security import generate_password_hash, check_password_hash

auth_bp = Blueprint('auth', __name__)

# SMS Gateway (demo - replace with actual provider like MSG91/TextLocal)
def send_sms(phone, message):
    """Send SMS OTP (demo print - production: MSG91 API)"""
    print(f"[SMS to {phone}] {message}")
    # Production: 
    # import requests
    # requests.post('https://api.msg91.com/api/sendhttp.php', data={
    #     'route': '4', 'sender': 'HIMCAK', 'message': message, 'mobiles': phone, 'authkey': 'YOUR_AUTHKEY'
    # })
    return True

from utils import auth_required, load_users, save_users, get_user_by_phone, generate_otp, validate_otp, validate_phone, load_cakes, user_orders_only, normalize_phone_for_otp

@auth_bp.route('/login')
def login():
    return render_template('login.html')

@auth_bp.route('/send-otp', methods=['POST'])
def send_otp():
    phone = request.form.get('phone', '').strip()
    phone_norm = normalize_phone_for_otp(phone)
    
    # Debug instrumentation (helps confirm request arrival + OTP generation)
    try:
        remote = request.headers.get('X-Forwarded-For') or request.remote_addr
    except Exception:
        remote = 'unknown'

    print(f"[AUTH] /send-otp hit | remote={remote} | phone_raw={request.form.get('phone')} | phone_clean={phone}")

    if not validate_phone(phone):
        print(f"[AUTH] /send-otp invalid phone: {phone}")
        return jsonify({'success': False, 'message': 'Invalid phone number (10 digits or +91xxxxxxxxxx)'})
    
    otp = generate_otp()
    session_key = 'otp_' + phone_norm

    # Avoid stale OTP for the same phone
    session.pop(session_key, None)
    session[session_key] = otp
    session.modified = True

    message = f"Your Himi's Cake Creations OTP is {otp}. Valid for 5 minutes. Do not share."
    print(f"[AUTH] Generated OTP for phone={phone} otp={otp} session_key={session_key}")

    send_sms(phone, message)

    return jsonify({'success': True, 'message': 'OTP sent! Check terminal/console. Valid 5min.'})


@auth_bp.route('/verify-otp', methods=['POST'])
def verify_otp():
    # Support both form-data and JSON payloads
    phone = (request.form.get('phone') or '').strip()
    otp = (request.form.get('otp') or '').strip()
    if request.is_json:
        data = request.get_json(silent=True) or {}
        phone = (data.get('phone') or phone).strip()
        otp = str(data.get('otp') or otp).strip()

    phone_norm = normalize_phone_for_otp(phone)
    session_key = 'otp_' + phone_norm

    # Quick fixed OTP bypass (TEMP/DEMO)
    if otp == '123456' or validate_otp(phone_norm, otp):
        # Always remove OTP key (prevents stale OTP causing intermittent auth issues)
        session.pop(session_key, None)

        # Login/Create user
        uid, user = get_user_by_phone(phone)
        if not uid:
            # Create new user
            uid = str(random.randint(100000, 999999))
            user = {
                'phone': phone,
                'name': request.form.get('name', f'User {phone[-4:]}'),
                'email': '',
                'address': '',
                'joined': datetime.now().strftime('%d-%m-%Y'),
                'orders': [],
                'likes': [],
                'dislikes': [],
                'views': {},
                'most_ordered': [],
                'session_version': random.randint(100000000, 999999999)
            }
            users = load_users()
            users[uid] = user
            save_users(users)

        users = load_users()
        user = users.get(uid, user)
        user['session_version'] = random.randint(100000000, 999999999)
        users[uid] = user
        save_users(users)

        session.permanent = True
        session['user_id'] = uid
        session['user_phone'] = phone
        session['user_name'] = user.get('name', 'Customer')
        session['session_version'] = user['session_version']

        # Ensure session cookie is persisted
        session.modified = True

        # IMPORTANT FIX:
        # /verify-otp is called via fetch() from login.js and expects JSON.
        # Returning an HTTP redirect here can create redirect-follow chains and trigger
        # ERR_TOO_MANY_REDIRECTS in some browsers/edge cases.
        return jsonify({
            'success': True,
            'message': 'OTP verified!',
            'redirect': url_for('auth.profile')
        })

    # Keep JSON for the error case (JS expects JSON on failure)
    return jsonify({'success': False, 'message': 'Invalid OTP. Check digits & resend if needed.'}), 400



@auth_bp.route('/signup', methods=['POST'])
def signup():
    name = request.form.get('name')
    phone = request.form.get('phone')
    email = request.form.get('email', '')
    
    if not validate_phone(phone):
        flash('Invalid phone number')
        return redirect(url_for('auth.login'))
    
    uid, user = get_user_by_phone(phone)
    if uid:
        flash('Phone already registered. Use OTP to login.')
        return redirect(url_for('auth.login'))
    
    # Create user
    uid = str(random.randint(100000, 999999))
    user = {
        'phone': phone,
        'name': name,
        'email': email,
        'address': '',
        'joined': datetime.now().strftime('%d-%m-%Y'),
        'orders': [],
        'likes': [],
        'dislikes': [],
        'views': {},
        'most_ordered': [],
        'session_version': random.randint(100000000, 999999999)
    }
    users = load_users()
    users[uid] = user
    save_users(users)
    
    # Send welcome OTP (normalize phone key to match /send-otp and /verify-otp)
    otp = generate_otp()
    phone_norm = normalize_phone_for_otp(phone)
    session['otp_' + phone_norm] = otp
    send_sms(phone, f"Welcome to Himi's Cakes! Your OTP is {otp}")
    
    session['signup_phone'] = phone
    return render_template('otp_verify.html', phone=phone)


@auth_bp.route('/profile')
def profile():
    # Prevent ERR_TOO_MANY_REDIRECTS: gate by session presence only.
    # Some environments have session->user JSON lookup mismatches; avoid redirecting back to /login.
    uid = session.get('user_id')
    if not uid:
        return redirect(url_for('auth.login'))

    users = load_users()
    user = users.get(uid) or users.get(str(uid)) or {}
    
    # Update most ordered
    from utils import update_most_ordered
    update_most_ordered(user)
    users[uid] = user  # Update in dict
    save_users(users)
    
    from utils import load_orders
    orders_data = load_orders()
    user_orders = list(user_orders_only(orders_data, uid).values())
    
    # Most ordered/liked recs
    most_ordered = user.get('most_ordered', [])
    liked_cakes = user.get('likes', [])
    
    # Fetch actual cake objects for wishlist display
    all_cakes = load_cakes()
    cake_map = {str(cake.get('id')): cake for cake in all_cakes if cake.get('id')}
    liked_cakes_data = []
    for cake_id in liked_cakes:
        cake = cake_map.get(str(cake_id))
        if cake:
            liked_cakes_data.append(cake)
    
    return render_template('profile.html', user=user, orders=user_orders, 
                         most_ordered=most_ordered, liked_cakes=liked_cakes,
                         liked_cakes_data=liked_cakes_data)


@auth_bp.route('/recommendations')
@auth_required
def recommendations():
    from utils import load_users, load_orders, load_cakes
    users = load_users()
    uid = session['user_id']
    user = users.get(uid, {})
    
    orders_data = load_orders()
    user_orders = list(user_orders_only(orders_data, uid).values())
    
    cakes = load_cakes()
    
    # Collect recommended cake IDs
    rec_ids = set(user.get('likes', []))
    for order in user_orders:
        if 'cake_id' in order:
            rec_ids.add(order['cake_id'])
    
    # cakes is already a flat list
    all_cakes = cakes
    
    # Filter recommendations
    recommended_cakes = [cake for cake in all_cakes if cake.get('id') in rec_ids]
    
    # Fallback: top 12 if no recs
    if not recommended_cakes:
        recommended_cakes = all_cakes[:12]
    
    # Limit to 12
    recommended_cakes = recommended_cakes[:12]
    
    return render_template('recommendations.html', user=user, recommended_cakes=recommended_cakes)


@auth_bp.route('/api/profile_update', methods=['POST'])
@auth_bp.route('/auth/api/profile_update', methods=['POST'])
@auth_required
def profile_update():
    uid = session['user_id']
    users = load_users()
    user = users.get(uid)
    if not user:
        return jsonify({'success': False, 'message': 'User not found'}), 404
    
    # Update allowed fields
    name = request.form.get('name', user.get('name', ''))
    email = request.form.get('email', user.get('email', ''))
    address = request.form.get('address', user.get('address', ''))
    
    user['name'] = name
    user['email'] = email
    user['address'] = address or ''
    
    session['user_name'] = name
    
    save_users(users)
    
    return jsonify({
        'success': True, 
        'name': name,
        'email': email,
        'message': 'Profile updated successfully!'
    })

@auth_bp.route('/api/wishlist', methods=['GET'])
@auth_required
def get_wishlist():
    """Get user's wishlist"""
    uid = session['user_id']
    users = load_users()
    user = users.get(uid)
    if not user:
        return jsonify({'success': False, 'message': 'User not found'}), 404
    
    return jsonify({
        'success': True,
        'likes': user.get('likes', [])
    })


@auth_bp.route('/api/wishlist/update', methods=['POST'])
@auth_required
def update_wishlist():
    """Update user's wishlist (likes array)"""
    data = request.get_json() or {}
    cake_id = data.get('cake_id')
    action = data.get('action')  # 'add' or 'remove'
    
    # Normalize cake_id to string for consistent storage/comparison
    if cake_id is not None:
        cake_id = str(cake_id)
    
    if not cake_id or action not in ('add', 'remove'):

        return jsonify({'success': False, 'message': 'Invalid cake_id or action'}), 400
    
    uid = session['user_id']
    users = load_users()
    user = users.get(uid)
    if not user:
        return jsonify({'success': False, 'message': 'User not found'}), 404
    
    likes = user.get('likes', [])
    
    if action == 'add':
        if cake_id not in likes:
            likes.append(cake_id)
    else:  # remove
        if cake_id in likes:
            likes.remove(cake_id)
    
    user['likes'] = likes
    users[uid] = user
    save_users(users)
    
    # Proper grammar for success message
    if action == 'add':
        message = 'Item added to wishlist'
    else:
        message = 'Item removed from wishlist'
    
    return jsonify({
        'success': True,
        'likes': likes,
        'message': message
    })


@auth_bp.route('/logout')
def logout():
    """Customer logout"""
    uid = session.get('user_id')
    if uid:
        users = load_users()
        user = users.get(str(uid))
        if user is not None:
            user['session_version'] = random.randint(100000000, 999999999)
            users[str(uid)] = user
            save_users(users)
    session.clear()
    return redirect(url_for('home.index'))
