"""
Order processing routes for Himi's Cake Creations
Handles order placement, payment, and WhatsApp receipt sending
"""

from flask import Blueprint, render_template, request, jsonify, session, redirect, url_for, Response
import uuid
import datetime
import json
import os

from utils import auth_required, get_current_user



order_bp = Blueprint('order', __name__)

# In-memory order storage (use database in production)
orders_db = {}

# UPI Payment Details - Replace with actual UPI ID
UPI_ID = "soumywasnik@okicici"
UPI_MERCHANT_NAME = "Himi's Cake Creations"


def generate_order_id():
    """Generate unique order ID"""
    import random
    import string

    while True:
        short_code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
        candidate = f"HCC-{short_code}"
        if candidate not in orders_db:
            return candidate


def save_order(order_data):
    """Save order to storage"""
    from utils import load_cakes, load_orders, save_orders

    cakes = load_cakes()

    # Auto-assign image_url
    cake_name = order_data.get('cake_name') or order_data.get('flavour', '')
    image_url = 'images/cake-placeholder.jpg'

    # Match cake image - cakes is now a flat list
    for cake in cakes:
        if cake.get('name', '').lower() in cake_name.lower() or cake.get('flavour', '').lower() in cake_name.lower():
            image_url = cake.get('image', image_url)
            break

    order_data['image_url'] = image_url

    order_id = order_data['order_id']
    orders_db.update(load_orders())
    orders_db[order_id] = order_data
    save_orders(orders_db)

    return order_id


def _load_orders_db():
    from utils import load_orders

    orders_db.update(load_orders())
    return orders_db


def _customer_order_or_response(order_id):
    from utils import current_user_id, order_belongs_to_user

    uid = current_user_id()
    if not uid:
        return None, (jsonify({'success': False, 'message': 'Unauthorized'}), 401)

    order_id_clean = str(order_id or '').strip().upper()
    order = _load_orders_db().get(order_id_clean)
    if not order:
        return None, (jsonify({'success': False, 'message': 'Order not found'}), 404)

    if not order_belongs_to_user(order, uid):
        return None, (jsonify({'success': False, 'message': 'Forbidden'}), 403)

    return order, None


def generate_order_summary(order):
    """Generate order summary text for WhatsApp"""
    summary = "🎂 *HIMI'S CAKE CREATIONS*\n"
    summary += "━━━━━━━━━━━━━━━━━━━━\n\n"
    summary += f"📋 *Order ID:* {order['order_id']}\n"
    summary += f"📅 *Date:* {order['order_date']}\n\n"
    summary += "*ORDER DETAILS*\n"
    summary += "━━━━━━━━━━━━━━━━━━━━\n"

    if order.get('order_type') == 'custom':
        summary += "🍰 *Custom Cake*\n"
        summary += f"• Type: {order.get('cake_type', 'N/A')}\n"
        summary += f"• Flavour: {order.get('flavour', 'N/A')}\n"
        summary += f"• Size: {order.get('size', 'N/A')} Pound\n"
        summary += f"• Design: {order.get('design_level', 'N/A')}\n"
        if order.get('message'):
            summary += f"• Message: {order['message']}\n"
    else:
        summary += f"🍰 *{order.get('cake_name', 'Cake')}*\n"
        summary += f"• Category: {order.get('category', 'N/A')}\n"
        summary += f"• Size: {order.get('size', 'N/A')} Pound\n"

    summary += "\n📍 *DELIVERY DETAILS*\n"
    summary += "━━━━━━━━━━━━━━━━━━━━\n"
    summary += f"• Name: {order.get('customer_name')}\n"
    summary += f"• Phone: {order.get('phone')}\n"
    summary += f"• Address: {order.get('address')}\n"
    summary += f"• Delivery Date: {order.get('delivery_date')}\n"
    summary += f"• Time Slot: {order.get('time_slot')}\n"

    summary += "\n💰 *PAYMENT SUMMARY*\n"
    summary += "━━━━━━━━━━━━━━━━━━━━\n"
    summary += f"• Cake Price: ₹{order.get('cake_price', 0)}\n"
    summary += f"• Delivery: ₹{order.get('delivery_charge', 0)}\n"
    summary += f"• Total: ₹{order.get('total_price', 0)}\n"
    summary += f"• Payment: {order.get('payment_status', 'Pending')}\n"

    summary += "\n━━━━━━━━━━━━━━━━━━━━\n"
    summary += "📱 Thank you for ordering!\n"
    summary += "We'll deliver happiness soon! 🎂"

    return summary


@order_bp.route('/order/details', methods=['GET', 'POST'])
def order_details():
    """
    Checkout details step.
    This acts as a gate before /order/summary so customer name/phone/address/etc are collected first.
    """
    if request.method == 'POST':
        # Merge with any existing pending payload
        pending = session.get('pending_order_payload') or {}
        # request.form is MultiDict; convert to plain dict of strings
        form_payload = {k: v for k, v in request.form.items()}

        pending.update(form_payload)
        session['pending_order_payload'] = pending

        # Go to order summary (it will validate & create order)
        return redirect(url_for('order.order_summary'))

    pending_payload = session.get('pending_order_payload') or request.args.to_dict()
    return render_template(
        'order_details.html',
        pending_payload=pending_payload
    )


@order_bp.route('/order/summary', methods=['POST'])
def order_summary():
    """Generate order summary page (gated by /order/details)."""
    from utils import get_current_user

    uid, user = get_current_user()
    order_type = request.form.get('order_type', 'custom') or 'custom'

    # Normalize user dict
    user = user if isinstance(user, dict) else {}
    uid = uid or ''

    # Helper: treat empty strings as missing
    def _filled(key):
        val = request.form.get(key)
        if val is None:
            return False
        if isinstance(val, str) and val.strip() == '':
            return False
        return True

    required_fields_by_type = {
        'custom': ['customer_name', 'phone', 'address', 'delivery_date', 'time_slot', 'message'],
        'premade': ['customer_name', 'phone', 'address', 'delivery_date', 'time_slot'],
        'cupcake_mix': ['customer_name', 'phone', 'address', 'delivery_date'],
    }
    required_fields = required_fields_by_type.get(order_type, ['delivery_date'])

    # Treat empty strings as missing (critical: request.form.get(...) returns "" for empty inputs)
    def _is_missing(val):
        if val is None:
            return True
        if isinstance(val, str) and val.strip() == '':
            return True
        return False

    effective = {
        'customer_name': request.form.get('customer_name') if request.form.get('customer_name') is not None else (user.get('name') if user else None),
        'phone': request.form.get('phone') if request.form.get('phone') is not None else (user.get('phone') if user else None),
        'address': request.form.get('address') if request.form.get('address') is not None else (user.get('address') if user else None),
        'message': request.form.get('message'),
        'delivery_date': request.form.get('delivery_date'),
        'time_slot': request.form.get('time_slot'),
    }

    missing = [f for f in required_fields if _is_missing(effective.get(f))]

    if missing:
        # Store everything (product payload + what we have) and redirect to details form
        payload = {k: v for k, v in request.form.items()}
        payload['order_type'] = order_type
        session['pending_order_payload'] = payload
        return redirect(url_for('order.order_details'))

    if order_type == 'custom':
        order_data = {
            'order_type': 'custom',
            'user_id': uid,
            'order_id': generate_order_id(),
            'order_date': datetime.datetime.now().strftime('%d-%m-%Y %H:%M'),
            'customer_name': (user.get('name') if user else '') or request.form.get('customer_name', ''),
            'phone': (user.get('phone') if user else '') or request.form.get('phone', ''),
            'email': (user.get('email') if user else '') or request.form.get('email', ''),
            'address': request.form.get('address') or (user.get('address') if user else ''),
            'delivery_date': request.form.get('delivery_date'),
            'time_slot': request.form.get('time_slot'),
            'cake_type': request.form.get('cake_type'),
            'flavour': request.form.get('flavour') or 'Vanilla',
            'size': request.form.get('size'),
            'design_level': request.form.get('design_level'),
            'message': request.form.get('message', ''),
            'instructions': request.form.get('instructions', ''),
            'reference_image': request.form.get('reference_image_filename') or session.get('reference_image', ''),
            'cake_price': int(request.form.get('cake_price', 0)),
            'delivery_charge': 50 if int(request.form.get('cake_price', 0)) < 500 else 0,
            'total_price': int(request.form.get('cake_price', 0)) + (50 if int(request.form.get('cake_price', 0)) < 500 else 0),
            'payment_status': 'Pending',
            'order_status': 'Received'
        }

    elif order_type == 'cupcake_mix':
        items_str = request.form.get('items', '[]')
        try:
            items = json.loads(items_str)
        except json.JSONDecodeError as e:
            print(f"JSON parse error: {e}, items_str: {items_str[:100]}")
            return jsonify({'error': 'Invalid cart items - check console for details'}), 400

        subtotal = sum(item['price'] * item['qty'] for item in items) if items else 0
        delivery_charge = 0 if subtotal >= 500 else 50
        total_price = subtotal + delivery_charge

        if items:
            mix_parts = []
            for item in items:
                total_pcs = item['qty'] * item['pack_size']
                mix_parts.append(f"{item['name'].split('(')[0].strip()} ({item['qty']}×{total_pcs}pcs)")
            mix_summary = ' + '.join(mix_parts)
        else:
            mix_summary = 'No items selected'

        order_data = {
            'order_type': 'cupcake_mix',
            'user_id': uid,
            'order_id': generate_order_id(),
            'order_date': datetime.datetime.now().strftime('%d-%m-%Y %H:%M'),
            'customer_name': user.get('name') or request.form.get('customer_name', 'Guest'),
            'phone': user.get('phone') or request.form.get('phone', 'N/A'),
            'email': user.get('email') or request.form.get('email', ''),
            'address': request.form.get('address') or user.get('address', 'N/A'),
            'delivery_date': request.form.get('delivery_date', 'ASAP'),
            'time_slot': request.form.get('time_slot', 'Any'),
            'items': items or [],
            'special_notes': request.form.get('special_notes', ''),
            'subtotal': subtotal,
            'delivery_charge': delivery_charge,
            'total_price': total_price,
            'cake_price': subtotal,
            'mix_summary': mix_summary,
            'payment_status': 'Pending',
            'order_status': 'Received'
        }

    else:
        # Premade cakes
        try:
            cake_price = int(request.form.get('cake_price', 0))
        except ValueError:
            cake_price = 0

        delivery_charge = 0 if cake_price >= 500 else 50
        total_price = cake_price + delivery_charge

        order_data = {
            'order_type': 'premade',
            'user_id': uid,
            'order_id': generate_order_id(),
            'order_date': datetime.datetime.now().strftime('%d-%m-%Y %H:%M'),
            'customer_name': user.get('name') if user else request.form.get('customer_name'),
            'phone': user.get('phone') if user else request.form.get('phone'),
            'email': user.get('email') if user else request.form.get('email', ''),
            'address': request.form.get('address') or (user.get('address') if user else ''),
            'delivery_date': request.form.get('delivery_date'),
            'time_slot': request.form.get('time_slot'),
            'cake_id': request.form.get('cake_id'),
            'cake_name': request.form.get('cake_name'),
            'category': request.form.get('category'),
            'size': request.form.get('size', ''),
            'quantity': int(request.form.get('quantity', 1)),
            'pack_size': request.form.get('pack_size', ''),
            'total_pieces': request.form.get('total_pieces', ''),
            'cake_price': cake_price,
            'delivery_charge': delivery_charge,
            'total_price': total_price,
            'payment_status': 'Pending',
            'order_status': 'Received'
        }

    # Save order
    save_order(order_data)

    # Store in session for WhatsApp
    session['current_order'] = order_data
    session.pop('pending_order_payload', None)

    # Generate UPI payment link
    upi_link = (
        f"upi://pay?pa={UPI_ID}"
        f"&pn={UPI_MERCHANT_NAME.replace(' ', '%20')}"
        f"&am={order_data['total_price']}"
        f"&cu=INR&tn=Order_{order_data['order_id']}"
    )

    return render_template(
        'order_summary.html',
        order=order_data,
        upi_id=UPI_ID,
        upi_link=upi_link,
    )


@order_bp.route('/order/confirm', methods=['POST'])
@auth_required
def confirm_order():
    """Confirm order after payment"""
    order_id = request.form.get('order_id')
    payment_method = request.form.get('payment_method', 'upi')

    order, error = _customer_order_or_response(order_id)
    if not error:
        order['payment_status'] = 'Paid'
        order['payment_method'] = payment_method
        order['payment_date'] = datetime.datetime.now().strftime('%d-%m-%Y %H:%M')
        save_order(order)

        # Link to user profile
        from utils import load_users, save_users

        users = load_users()
        uid = str(session.get('user_id'))
        user = users.get(uid)

        if uid and user:
            if 'orders' not in user:
                user['orders'] = []
            user['orders'].append({
                'order_id': order['order_id'],
                'date': order['order_date'],
                'status': order['order_status'],
                'total': order['total_price']
            })
            users[uid] = user
            save_users(users)
            print(f"=== ORDER LINKED to user {uid} ===")

        whatsapp_message = generate_order_summary(order)

        return render_template(
            'order_confirmed.html',
            order=order,
            whatsapp_message=whatsapp_message,
        )

    return error


@order_bp.route('/order/whatsapp-receipt', methods=['POST'])
@auth_required
def whatsapp_receipt():
    """Send order receipt via WhatsApp"""
    order_id = request.form.get('order_id')
    phone = request.form.get('phone')

    order, error = _customer_order_or_response(order_id)
    if not error:
        message = generate_order_summary(order)

        encoded_message = message.replace('*', '').replace('_', '').replace('\n', '%0A')
        whatsapp_url = f"https://wa.me/{phone}?text={encoded_message}"

        return jsonify({
            'success': True,
            'whatsapp_url': whatsapp_url,
            'message': message
        })

    return error


@order_bp.route('/order/tracking/<order_id>')
@auth_required
def track_order(order_id):
    """Track order status"""
    print(f"DEBUG TRACK: Input='{order_id}'")

    _load_orders_db()

    print(f"DEBUG: Available keys: {list(orders_db.keys())}")

    order_id_clean = order_id.strip().upper()
    print(f"DEBUG: Clean ID='{order_id_clean}'")

    order = orders_db.get(order_id_clean)
    if order is None:
        print("DEBUG: Order None - not found")
        return render_template('order_tracking.html', error="Order not found. Check ID or try uppercase.")

    from utils import order_belongs_to_user

    if not order_belongs_to_user(order):
        return render_template('order_tracking.html', error="You do not have access to this order."), 403

    print(f"DEBUG: Order found: {order.get('order_id', 'N/A')}")
    return render_template('order_tracking.html', order=order)


@order_bp.route('/api/orders', methods=['GET'])
def get_orders():
    """Get orders visible to the current authenticated principal."""
    from utils import current_user_id, is_admin_session, user_orders_only

    orders = _load_orders_db()
    if is_admin_session():
        return jsonify(list(orders.values()))

    uid = current_user_id()
    if not uid:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401

    return jsonify(list(user_orders_only(orders, uid).values()))


@order_bp.route('/api/order/<order_id>', methods=['GET'])
@auth_required
def get_order(order_id):
    """Get specific order for real-time tracking"""
    order, error = _customer_order_or_response(order_id)
    if not error:
        order = order.copy()
        order['order_status'] = order.get('order_status', 'Received')
        return jsonify(order)
    return error


@order_bp.route('/cancel/<order_id>')
@auth_required
def cancel_order(order_id):
    """Cancel an order"""
    order_id = order_id.strip().upper()
    order, error = _customer_order_or_response(order_id)

    if not error:
        if order.get('order_status') not in ['Delivered', 'Cancelled']:
            order['order_status'] = 'Cancelled'
            order['cancel_date'] = datetime.datetime.now().strftime('%d-%m-%Y %H:%M')
            save_order(order)
            return f'<div class="alert alert-success">Order <strong>{order_id}</strong> cancelled successfully!</div><a href="/orders/orders" class="btn btn-primary">← View Orders</a>'
        return f'<div class="alert alert-warning">Cannot cancel (already {order["order_status"]})</div>'

    return error


@order_bp.route('/reorder/<order_id>')
@auth_required
def reorder_order(order_id):
    """Reorder an order"""
    order_id = order_id.strip().upper()
    order, error = _customer_order_or_response(order_id)

    if not error:
        session['reorder_data'] = order
        return redirect(url_for('order.order_summary', order_type=order.get('order_type', 'premade')))

    return error

