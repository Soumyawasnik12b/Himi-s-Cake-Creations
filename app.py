"""
Himi's Cake Creations - Main Flask Application
A premium bakery website with online ordering, custom cake builder, and admin dashboard
"""

from flask import Flask, render_template, request, redirect, url_for, jsonify, session
import json
import os
from datetime import datetime
import random
import uuid

app = Flask(__name__)
app.secret_key = 'himis_cake_secret_key_2024_v2_fixed'
app.config['SESSION_PERMANENT'] = True
app.config['PERMANENT_SESSION_LIFETIME'] = 3600  # 1hr
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024 # 16MB for uploads
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
# Force cookie over HTTP as well to prevent external-browser/session redirect loops on localhost/LAN
app.config['SESSION_COOKIE_SECURE'] = False



# File upload configuration
UPLOAD_FOLDER = 'uploads'
MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH

# Create uploads folder if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Import routes from separate modules
from routes import home_bp, gallery_bp, customize_bp, order_bp, admin_bp, contact_bp, about_bp, faq_bp, api_bp, auth_bp, orders_bp, customer_bp
from routes.ai_features import ai_bp


# Register blueprints
app.register_blueprint(home_bp)
app.register_blueprint(gallery_bp)
app.register_blueprint(customize_bp)
app.register_blueprint(order_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(contact_bp)
app.register_blueprint(about_bp)
app.register_blueprint(faq_bp)
app.register_blueprint(ai_bp)

app.register_blueprint(api_bp)
from routes import api_wishlist
app.register_blueprint(api_wishlist.wishlist_bp)
app.register_blueprint(auth_bp)
app.register_blueprint(orders_bp)
app.register_blueprint(customer_bp)

# Initialize data files on startup (for older Flask versions)
from utils import initialize_data


@app.before_request
def validate_customer_session():
    """Drop stale customer sessions before any route can read another account's state."""
    if not session.get('user_id'):
        # Allow guest checkout/order-summary endpoint
        if request.path.startswith('/order/summary'):
            return None

        # Public pages (guests can browse without login)
        public_prefixes = (
            '/',                 # home/index
            '/gallery',          # gallery page
            '/customize',        # customization builder (guest allowed)
            '/about',
            '/contact',
            '/faq',
            '/recommendations',
        )
        if request.path == '/' or request.path.startswith(public_prefixes[1:]):
            return None

        # IMPORTANT: prevent redirect loops on auth endpoints
        if request.path in ['/login', '/send-otp', '/verify-otp', '/signup', '/logout']:
            return None

        # Allow static assets without auth (prevents breakage from redirect HTML)
        if request.path.startswith('/static/'):
            return None

        # For all other routes, redirect unauthenticated users to login
        return redirect(url_for('auth.login'))

    from utils import get_current_user
    uid, _ = get_current_user()
    if not uid:
        if request.path.startswith('/api/'):
            return jsonify({'success': False, 'message': 'Unauthorized'}), 401
        return redirect(url_for('auth.login'))

# Prevent sensitive per-user pages from being cached by browsers/proxies.
# This reduces the chance of showing previous-user data after login/logout.
@app.after_request
def add_customer_no_cache_headers(response):
    try:
        # Apply to customer dashboard pages + all authenticated APIs.
        is_customer_html = request.path.startswith('/profile') or request.path.startswith('/orders') or \
                           request.path.startswith('/payments') or request.path.startswith('/total-spent')
        is_customer_api = request.path.startswith('/api/') or request.path.startswith('/auth/api/')
        if is_customer_html or is_customer_api:
            response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
            response.headers['Pragma'] = 'no-cache'
            response.headers['Expires'] = '0'
    except Exception:
        pass
    return response

try:
    @app.before_first_request
    def initialize():
        initialize_data()
except AttributeError:
    # For newer Flask versions, call initialization directly before running app
    pass

if __name__ == "__main__":
    # Initialize data before running
    initialize_data()
    app.run(debug=False, host='0.0.0.0', port=5000)
