"""
Admin routes for Himi's Cake Creations
Dashboard for order management and tracking
"""

from flask import Blueprint, render_template, request, jsonify, session, redirect, url_for
import json
import datetime
import os
import uuid
from functools import wraps
from werkzeug.utils import secure_filename

admin_bp = Blueprint('admin', __name__)

# Legacy fallback credentials
ADMIN_USERNAME = "himi"
ADMIN_PASSWORD = "cake123"

# RBAC + admin security config
ADMIN_SESSION_TIMEOUT_MINUTES = 60
ROLE_HIERARCHY = {
    "Owner": 5,
    "Manager": 4,
    "Baker": 3,
    "Support": 2,
    "Delivery Admin": 1
}
ROLE_PII_ACCESS = {"Owner", "Manager", "Support"}

DATA_DIR = 'data'
ADMIN_USERS_FILE = os.path.join(DATA_DIR, 'admin_users.json')
AUDIT_LOGS_FILE = os.path.join(DATA_DIR, 'audit_logs.json')
ADMIN_FILTERS_FILE = os.path.join(DATA_DIR, 'admin_saved_filters.json')
SYSTEM_HEALTH_FILE = os.path.join(DATA_DIR, 'system_health.json')

# === SIMPLIFIED LOCAL UTILS ===
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
ALLOWED_MIME_TYPES = {'image/png', 'image/jpeg', 'image/gif', 'image/webp'}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def allowed_mime(mimetype):
    return (mimetype or '').lower() in ALLOWED_MIME_TYPES


def _now_iso():
    return datetime.datetime.utcnow().isoformat()


def _read_json_file(path, default):
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return default


def _write_json_file(path, payload):
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)


def _ensure_admin_data_files():
    if not os.path.exists(ADMIN_USERS_FILE):
        _write_json_file(ADMIN_USERS_FILE, {
            "himi": {
                "username": "himi",
                "password": "cake123",
                "role": "Owner",
                "name": "Himi Admin",
                "two_fa_enabled": False,
                "session_version": 1
            }
        })
    if not os.path.exists(AUDIT_LOGS_FILE):
        _write_json_file(AUDIT_LOGS_FILE, [])
    if not os.path.exists(ADMIN_FILTERS_FILE):
        _write_json_file(ADMIN_FILTERS_FILE, {})
    if not os.path.exists(SYSTEM_HEALTH_FILE):
        _write_json_file(SYSTEM_HEALTH_FILE, {
            "failed_apis": 0,
            "queue_delay_seconds": 0,
            "payment_gateway_errors": 0,
            "updated_at": _now_iso()
        })


def _load_admin_users():
    _ensure_admin_data_files()
    return _read_json_file(ADMIN_USERS_FILE, {})


def _append_audit_log(action, target_type=None, target_id=None, changes=None, metadata=None):
    _ensure_admin_data_files()
    logs = _read_json_file(AUDIT_LOGS_FILE, [])
    logs.append({
        "id": str(uuid.uuid4()),
        "timestamp": _now_iso(),
        "admin_user": session.get('admin_user', {}).get('username', 'unknown'),
        "admin_role": session.get('admin_user', {}).get('role', 'Unknown'),
        "action": action,
        "target_type": target_type,
        "target_id": target_id,
        "changes": changes or {},
        "metadata": metadata or {}
    })
    _write_json_file(AUDIT_LOGS_FILE, logs[-2000:])


def _is_admin_authenticated():
    admin_user = session.get('admin_user')
    if not admin_user:
        return False

    last_seen = session.get('admin_last_seen')
    if not last_seen:
        return False

    try:
        last_dt = datetime.datetime.fromisoformat(last_seen)
    except Exception:
        return False

    if datetime.datetime.utcnow() - last_dt > datetime.timedelta(minutes=ADMIN_SESSION_TIMEOUT_MINUTES):
        session.pop('admin_user', None)
        session.pop('admin_last_seen', None)
        return False

    session['admin_last_seen'] = _now_iso()
    return True


def admin_required(min_role=None):
    def decorator(view_func):
        @wraps(view_func)
        def wrapped(*args, **kwargs):
            if not _is_admin_authenticated():
                if request.path.startswith('/admin/api/') or request.path.endswith('update-status') or request.path.endswith('/delete'):
                    return jsonify({'success': False, 'error': 'Not authorized'}), 401
                return redirect(url_for('admin.admin_login'))

            if min_role:
                user_role = session.get('admin_user', {}).get('role', '')
                if ROLE_HIERARCHY.get(user_role, 0) < ROLE_HIERARCHY.get(min_role, 0):
                    if request.path.startswith('/admin/api/') or request.path.endswith('update-status') or request.path.endswith('/delete'):
                        return jsonify({'success': False, 'error': 'Forbidden'}), 403
                    return render_template('admin/login.html', error='You do not have permission to access this page.'), 403
            return view_func(*args, **kwargs)
        return wrapped
    return decorator


def mask_pii(value, role):
    if role in ROLE_PII_ACCESS:
        return value
    if not value:
        return value
    s = str(value)
    if '@' in s:
        name, domain = s.split('@', 1)
        return (name[:2] + '***@' + domain) if len(name) > 2 else ('***@' + domain)
    if len(s) <= 4:
        return '*' * len(s)
    return s[:2] + ('*' * (len(s) - 4)) + s[-2:]


def load_cakes_catalog():
    try:
        with open('data/cakes.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return {}

def build_cake_indexes(catalog):
    by_category_id = {}
    by_image = set()

    if not isinstance(catalog, dict):
        return by_category_id, by_image

    for category, items in catalog.items():
        if not isinstance(items, list):
            continue
        for item in items:
            if not isinstance(item, dict):
                continue
            item_id = str(item.get('id', '')).strip().lower()
            image_name = str(item.get('image', '')).strip()
            if item_id:
                by_category_id[(str(category).strip().lower(), item_id)] = image_name
            if image_name:
                by_image.add(image_name.lower())

    return by_category_id, by_image

def save_cake_image(image, filename, replace_existing=False):
    os.makedirs('static/images', exist_ok=True)
    filepath = os.path.join('static/images', filename)

    image.seek(0, os.SEEK_END)
    size = image.tell()
    image.seek(0)

    if size > MAX_FILE_SIZE:
        return False, f"❌ {filename}: File too large (max 5MB)"

    if os.path.exists(filepath) and not replace_existing:
        return False, f"⚠️ {filename}: already exists (skipped)"

    image.save(filepath)
    if os.path.exists(filepath) and replace_existing:
        return True, f"✅ {filename}: replaced in static/images/"
    return True, f"✅ {filename}: saved to static/images/"

def get_stats():
    """Single source stats + orders data"""
    orders = load_orders()
    orders_list = list(orders.values())

    total_orders = len(orders_list)
    pending_orders = len([o for o in orders_list if o.get('order_status') == 'Received'])
    in_process = len([o for o in orders_list if o.get('order_status') == 'In Process'])
    ready = len([o for o in orders_list if o.get('order_status') == 'Ready'])
    out_for_delivery = len([o for o in orders_list if o.get('order_status') == 'Out for Delivery'])
    delivered = len([o for o in orders_list if o.get('order_status') == 'Delivered'])
    total_revenue = sum([o.get('total_price', 0) for o in orders_list if o.get('payment_status') == 'Paid'])

    recent_orders = sorted(orders_list, key=lambda x: x.get('order_date', ''), reverse=True)[:10]

    stats = {
        'total_orders': total_orders,
        'pending_orders': pending_orders,
        'in_process': in_process,
        'ready': ready,
        'out_for_delivery': out_for_delivery,
        'delivered': delivered,
        'total_revenue': total_revenue
    }

    return stats, recent_orders, orders_list, orders  # full orders dict for update/delete

# Load orders from file
def load_orders():
    try:
        with open('data/orders.json', 'r') as f:
            return json.load(f)
    except:
        return {}

# Save orders to file
def save_orders(orders):
    os.makedirs('data', exist_ok=True)
    with open('data/orders.json', 'w') as f:
        json.dump(orders, f, indent=2)

@admin_bp.route('/admin')
def admin_login():
    """Admin login page"""
    return render_template('admin/login.html')

@admin_bp.route('/admin/auth', methods=['POST'])
def admin_auth():
    """Admin authentication with RBAC session payload"""
    _ensure_admin_data_files()
    username = (request.form.get('username') or '').strip()
    password = request.form.get('password') or ''

    admin_users = _load_admin_users()
    account = admin_users.get(username)

    # Backward compatibility: allow legacy credentials
    if not account and username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
        account = {
            "username": ADMIN_USERNAME,
            "password": ADMIN_PASSWORD,
            "role": "Owner",
            "name": "Himi Admin",
            "two_fa_enabled": False
        }

    if account and password == account.get('password'):
        session['admin_user'] = {
            'username': account.get('username', username),
            'role': account.get('role', 'Support'),
            'name': account.get('name', username),
            'two_fa_enabled': bool(account.get('two_fa_enabled', False))
        }
        session['admin_last_seen'] = _now_iso()
        session.pop('admin_logged_in', None)  # migrate old key if present
        _append_audit_log('admin_login', target_type='admin_user', target_id=username)
        return redirect(url_for('admin.dashboard'))

    return render_template('admin/login.html', error="Invalid credentials")

@admin_bp.route('/admin/logout')
def admin_logout():
    """Admin logout"""
    _append_audit_log('admin_logout', target_type='admin_user', target_id=session.get('admin_user', {}).get('username'))
    session.pop('admin_user', None)
    session.pop('admin_last_seen', None)
    session.pop('admin_logged_in', None)
    return redirect(url_for('admin.admin_login'))

@admin_bp.route('/admin/dashboard')
@admin_required(min_role='Delivery Admin')
def dashboard():
    """Admin dashboard with order overview"""
    stats, recent_orders, orders_list, _ = get_stats()

    return render_template('admin/dashboard_final.html',
                         stats=stats,
                         recent_orders=recent_orders,
                         all_orders=orders_list,
                         admin_user=session.get('admin_user', {}))

@admin_bp.route('/admin/cake-upload', methods=['GET', 'POST'])
@admin_required(min_role='Manager')
def cake_upload():
    """Upload cake images with mapping/override/replace controls"""

    if request.method == 'POST':
        images = request.files.getlist('images')
        category = (request.form.get('category') or '').strip().lower()
        cake_id = (request.form.get('cake_id') or '').strip().lower()
        filename_override_raw = (request.form.get('filename') or '').strip()
        replace_existing = (request.form.get('replace_existing') == '1')

        messages = []
        success = []
        warnings = []
        errors = []

        if not images:
            return render_template(
                'admin/cake_upload.html',
                messages=['❌ No files received. Select images and try again.']
            )

        received_names = [img.filename for img in images if img and img.filename]
        if len(received_names) == 0:
            return render_template(
                'admin/cake_upload.html',
                messages=['❌ No image selected. Click the upload area, choose files, then upload again.']
            )

        catalog = load_cakes_catalog()
        by_category_id, by_image = build_cake_indexes(catalog)

        override_name = secure_filename(filename_override_raw) if filename_override_raw else ''
        if filename_override_raw and not override_name:
            errors.append(f"❌ Invalid filename override: {filename_override_raw}")

        if override_name and len(images) > 1:
            warnings.append("⚠️ Filename override is applied only for single file upload; using original/mapped names for all files.")

        for idx, image in enumerate(images):
            if not image or image.filename == '':
                continue

            original_name = image.filename
            original_safe = secure_filename(original_name)

            if not original_safe:
                errors.append(f"❌ Invalid filename: {original_name}")
                continue

            if not allowed_file(original_safe):
                errors.append(f"❌ Invalid file type: {original_name} (allowed: png,jpg,jpeg,gif,webp)")
                continue

            if not allowed_mime(image.mimetype):
                errors.append(f"❌ Invalid MIME type: {original_name} ({image.mimetype or 'unknown'})")
                continue

            resolved_name = original_safe

            # Priority 1: explicit override (single file only)
            if override_name and len(images) == 1:
                resolved_name = override_name
            # Priority 2: category + cake_id mapping
            elif category and cake_id:
                mapped = by_category_id.get((category, cake_id))
                if mapped:
                    resolved_name = secure_filename(mapped)
                else:
                    warnings.append(f"⚠️ No cakes.json mapping found for {category}/{cake_id}; used original filename for {original_name}.")
            # Priority 3: if original filename matches catalog image, keep as-is; else allow upload but warn
            else:
                if original_safe.lower() not in by_image:
                    warnings.append(f"⚠️ {original_name} does not match cakes.json image names; uploaded anyway.")

            ok, result_msg = save_cake_image(image, resolved_name, replace_existing=replace_existing)
            if ok:
                success.append(result_msg)
            else:
                if result_msg.startswith("⚠️"):
                    warnings.append(result_msg)
                else:
                    errors.append(result_msg)

        messages.append(f"✅ Server received: {', '.join(received_names)}")
        if success:
            messages.extend(success)
        if warnings:
            messages.extend(warnings)
        if errors:
            messages.extend(errors)

        return render_template('admin/cake_upload.html', messages=messages)

    return render_template('admin/cake_upload.html')


@admin_bp.route('/admin/inventory')
@admin_required(min_role='Baker')
def inventory():
    """Inventory management"""
    stats, _, _, _ = get_stats()
    return render_template('admin/inventory.html', stats=stats, admin_user=session.get('admin_user', {}))

@admin_bp.route('/admin/orders')
@admin_required(min_role='Delivery Admin')
def all_orders():
    """View all orders"""
    stats, _, orders_list, _ = get_stats()

    # Filter by status
    status_filter = request.args.get('status', 'all')
    filtered_orders = [o for o in orders_list if o.get('order_status') == status_filter] if status_filter != 'all' else orders_list

    # Sort by date
    filtered_orders = sorted(filtered_orders, key=lambda x: x.get('order_date', ''), reverse=True)

    role = session.get('admin_user', {}).get('role', 'Delivery Admin')
    for order in filtered_orders:
        order['phone'] = mask_pii(order.get('phone'), role)
        if order.get('customer_email'):
            order['customer_email'] = mask_pii(order.get('customer_email'), role)

    return render_template('admin/orders.html', orders=filtered_orders, current_filter=status_filter, stats=stats, admin_user=session.get('admin_user', {}))

@admin_bp.route('/admin/order/<order_id>')
@admin_required(min_role='Delivery Admin')
def order_detail(order_id):
    """View order details"""
    orders = load_orders()
    order = orders.get(order_id)

    if not order:
        return "Order not found", 404

    role = session.get('admin_user', {}).get('role', 'Delivery Admin')
    order['phone'] = mask_pii(order.get('phone'), role)
    if order.get('customer_email'):
        order['customer_email'] = mask_pii(order.get('customer_email'), role)

    return render_template('admin/order_detail.html', order=order, admin_user=session.get('admin_user', {}))

@admin_bp.route('/admin/order/update-status', methods=['POST'])
@admin_required(min_role='Baker')
def update_order_status():
    """Update order status"""
    order_id = request.form.get('order_id')
    new_status = request.form.get('status')

    orders = load_orders()

    if order_id in orders:
        orders[order_id]['order_status'] = new_status
        orders[order_id]['status_updated'] = datetime.datetime.now().strftime('%d-%m-%Y %H:%M')
        orders[order_id]['status_updated_by'] = 'Admin'
        save_orders(orders)
        _append_audit_log(
            'order_status_update',
            target_type='order',
            target_id=order_id,
            changes={'order_status': new_status}
        )
        return jsonify({'success': True, 'message': f'Order {order_id} status updated to {new_status}'})

    return jsonify({'success': False, 'error': 'Order not found'}), 404

@admin_bp.route('/admin/order/delete', methods=['POST'])
@admin_required(min_role='Manager')
def delete_order():
    """Delete an order"""
    order_id = request.form.get('order_id')
    orders = load_orders()

    if order_id in orders:
        deleted = orders.get(order_id, {})
        del orders[order_id]
        save_orders(orders)
        _append_audit_log(
            'order_delete',
            target_type='order',
            target_id=order_id,
            changes={'deleted_order_snapshot': deleted}
        )
        return jsonify({'success': True, 'message': f'Order {order_id} deleted'})

    return jsonify({'success': False, 'error': 'Order not found'}), 404

@admin_bp.route('/admin/customers')
@admin_required(min_role='Support')
def customers():
    """Admin customers page"""
    # Load customers/users
    users_path = os.path.join(DATA_DIR, 'users.json')
    users_raw = _read_json_file(users_path, {})

    # Load orders
    orders_path = os.path.join(DATA_DIR, 'orders.json')
    orders_raw = _read_json_file(orders_path, {})  # dict keyed by order_id

    # Normalize orders list
    orders_list = []
    if isinstance(orders_raw, dict):
        orders_list = list(orders_raw.values())
    elif isinstance(orders_raw, list):
        orders_list = orders_raw

    def parse_order_dt(val):
        # format seen in data/orders.json: "05-04-2026 12:34"
        if not val:
            return None
        try:
            return datetime.datetime.strptime(val, "%d-%m-%Y %H:%M")
        except Exception:
            try:
                return datetime.datetime.fromisoformat(val)
            except Exception:
                return None

    # Determine which user records to treat as "customers"
    # Skip non-customer keys like "admin"
    customer_keys = []
    for k, v in (users_raw or {}).items():
        if k == 'admin':
            continue
        if not isinstance(v, dict):
            continue
        name = (v.get('name') or '').strip()
        phone = (v.get('phone') or '').strip()
        # include if we have at least one meaningful identifier
        if name or phone:
            customer_keys.append(k)

    # Compute counts from users.json primarily, but validate with orders where possible
    total_customers = len(customer_keys)
    now = datetime.datetime.utcnow()
    ninety_days_ago = now - datetime.timedelta(days=90)

    # Orders by phone/name (best-effort)
    orders_by_phone = {}
    for o in orders_list:
        phone = (o.get('phone') or '').strip()
        if phone:
            orders_by_phone.setdefault(phone, []).append(o)

    active_customers = 0
    repeat_customers = 0
    new_customers_month = 0

    # VIP heuristic (best-effort): VIP if total_spent >= 15000 OR orders_count >= 5
    vip_customers = 0
    vip_threshold_spent = 15000
    repeat_threshold_orders = 5

    # Prepare customer rows for table
    customers_rows = []
    current_month = f"{now.month:02d}"
    current_year = str(now.year)

    for k in customer_keys:
        u = users_raw.get(k, {}) if isinstance(users_raw, dict) else {}
        if not isinstance(u, dict):
            continue

        name = (u.get('name') or '').strip()
        email = (u.get('email') or '').strip()
        phone = (u.get('phone') or '').strip()
        joined = (u.get('joined') or '').strip()

        orders_count = int(u.get('orders_count') or 0)
        total_spent = 0
        try:
            total_spent = int(u.get('total_spent') or 0)
        except Exception:
            total_spent = 0

        # If users.json has no orders_count, compute from orders
        if orders_count == 0 and phone and phone in orders_by_phone:
            orders_count = len(orders_by_phone.get(phone, []))

        # If total_spent missing, compute from orders (best-effort)
        if total_spent == 0 and phone and phone in orders_by_phone:
            total_spent = 0
            for o in orders_by_phone.get(phone, []):
                try:
                    amt = int(o.get('total_price', 0) or 0)
                except Exception:
                    amt = 0
                total_spent += amt

        # Active customer = any order in last 90 days
        is_active = False
        if phone and phone in orders_by_phone:
            for o in orders_by_phone.get(phone, []):
                dt = parse_order_dt(o.get('order_date'))
                if dt and dt >= ninety_days_ago:
                    is_active = True

        if is_active:
            active_customers += 1

        if orders_count >= 2:
            repeat_customers += 1

        # New this month: prefer joined field "DD-MM-YYYY", else first order date
        is_new_month = False
        if joined:
            try:
                jd = datetime.datetime.strptime(joined, "%d-%m-%Y")
                if jd.year == now.year and f"{jd.month:02d}" == current_month:
                    is_new_month = True
            except Exception:
                pass
        if not is_new_month and phone and phone in orders_by_phone:
            # first order date
            first_dt = None
            for o in orders_by_phone.get(phone, []):
                dt = parse_order_dt(o.get('order_date'))
                if dt and (first_dt is None or dt < first_dt):
                    first_dt = dt
            if first_dt and first_dt.year == now.year and f"{first_dt.month:02d}" == current_month:
                is_new_month = True

        if is_new_month:
            new_customers_month += 1

        # VIP
        is_vip = (total_spent >= vip_threshold_spent) or (orders_count >= repeat_threshold_orders)
        if is_vip:
            vip_customers += 1

        # Pick recent order for table "Joined/Last activity" (we keep Joined only in UI)
        recent_orders = []
        if phone and phone in orders_by_phone:
            recent_orders = sorted(orders_by_phone.get(phone, []), key=lambda x: parse_order_dt(x.get('order_date')) or datetime.datetime.min, reverse=True)[:1]

        customers_rows.append({
            "name": name or phone or k,
            "email": email,
            "phone": phone,
            "orders_count": orders_count,
            "total_spent": total_spent,
            "joined": joined,
            "last_order": recent_orders[0].get('order_date') if recent_orders else '',
            "is_active": is_active,
            "is_vip": is_vip
        })

    # Sort customers: VIP first, then total_spent desc
    customers_rows = sorted(customers_rows, key=lambda x: (bool(x.get('is_vip')), x.get('total_spent', 0)), reverse=True)

    kpis = {
        "total_customers": total_customers,
        "active_customers": active_customers,
        "total_orders": len(orders_list),
        "repeat_customers": repeat_customers,
        "new_customers_month": new_customers_month,
        "vip_customers": vip_customers
    }

    return render_template(
        'admin/customers.html',
        kpis=kpis,
        customers_rows=customers_rows,
        admin_user=session.get('admin_user', {})
    )

@admin_bp.route('/admin/payments')
@admin_required(min_role='Support')
def payments():
    """Admin payments page (full payment history + settlement summary)"""
    from utils import load_orders

    orders_dict = load_orders() or {}
    # orders.json looks like a dict of {order_id: order_payload}
    orders_list = list(orders_dict.values()) if isinstance(orders_dict, dict) else list(orders_dict)

    # Ensure we have a stable list for template usage
    for o in orders_list:
        # Normalize common fields if missing
        if 'order_id' not in o:
            o['order_id'] = o.get('id') or o.get('_id') or o.get('orderId') or ''
        if 'order_date' not in o:
            o['order_date'] = o.get('date') or o.get('created_at') or ''
        if 'total_price' not in o:
            try:
                o['total_price'] = int(o.get('amount', 0) or 0)
            except Exception:
                o['total_price'] = 0

        # Fallbacks for payment fields
        if not o.get('payment_method'):
            o['payment_method'] = o.get('method') or 'UPI'
        if not o.get('payment_status'):
            o['payment_status'] = 'Pending'

    # Settlement summary
    payment_statuses = {}
    total_paid_amount = 0
    total_pending_amount = 0
    total_failed_amount = 0

    # “failed transactions” are derived from payment_status (since no explicit failed flag found)
    for o in orders_list:
        ps = o.get('payment_status', 'Pending')
        payment_statuses[ps] = payment_statuses.get(ps, 0) + 1

        amount = o.get('total_price', 0) or 0
        if ps == 'Paid':
            total_paid_amount += amount
        elif ps in ('Pending', 'Processing'):
            total_pending_amount += amount
        else:
            # treat everything else as failed/other
            total_failed_amount += amount

    settlement_summary = {
        "counts": payment_statuses,
        "totals": {
            "paid_amount": total_paid_amount,
            "pending_amount": total_pending_amount,
            "failed_amount": total_failed_amount
        }
    }

    return render_template('admin/payments.html', orders=orders_list, settlement_summary=settlement_summary)

@admin_bp.route('/admin/reports')
@admin_required(min_role='Manager')
def reports():
    """Admin reports page"""
    return render_template('admin/reports.html')

@admin_bp.route('/admin/settings')
@admin_required(min_role='Owner')
def settings():
    """Admin settings page"""
    return render_template('admin/settings.html')

@admin_bp.route('/admin/api/stats')
@admin_bp.route('/admin/api/charts')
@admin_required(min_role='Delivery Admin')
def api_stats():
    """Stats + health summary for dashboard"""
    stats, _, orders_list, _ = get_stats()

    health = _read_json_file(SYSTEM_HEALTH_FILE, {
        "failed_apis": 0,
        "queue_delay_seconds": 0,
        "payment_gateway_errors": 0,
        "updated_at": _now_iso()
    })
    return jsonify({
        'total_orders': stats['total_orders'],
        'pending_orders': stats['pending_orders'],
        'in_process': stats['in_process'],
        'ready': stats.get('ready', 0),
        'out_for_delivery': stats.get('out_for_delivery', 0),
        'delivered': stats['delivered'],
        'total_revenue': stats['total_revenue'],
        # JS compatible
        'pending': stats['pending_orders'],
        'status_breakdown': {
            'pending': stats['pending_orders'],
            'in_process': stats['in_process'],
            'ready': stats.get('ready', 0),
            'out_for_delivery': stats.get('out_for_delivery', 0),
            'delivered': stats['delivered']
        },
        'health': health
    })
