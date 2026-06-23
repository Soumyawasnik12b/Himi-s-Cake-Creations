from flask import Blueprint, render_template
import utils

orders_bp = Blueprint('orders', __name__, url_prefix='/orders')

@orders_bp.route('/orders')
@utils.auth_required
def user_orders():
    """User's personal orders page"""
    # Load all orders
    orders_db = utils.load_orders()
    
    # Filter orders for this user by explicit authenticated user_id only.
    user_orders = []
    for order_id, order in utils.user_orders_only(orders_db).items():
        user_orders.append({
            **order,
            'order_id': order_id
        })
    
    # Sort by date desc
    user_orders.sort(key=lambda o: o.get('order_date', ''), reverse=True)
    
    return render_template('customer/orders.html', 
                          orders=user_orders,
                          user_phone='')

@orders_bp.route('/order-detail/<order_id>')
@utils.auth_required
def order_detail(order_id):
    """Customer order detail page - restored"""
    from utils import load_orders, current_user_id, order_belongs_to_user
    
    orders_db = load_orders()
    order_id_clean = str(order_id).strip().upper()
    order = orders_db.get(order_id_clean)
    
    if not order:
        return "Order not found", 404
    
    # Verify ownership
    uid = current_user_id()
    if not order_belongs_to_user(order, uid):
        return "You do not have access to this order", 403
    
    # Add back_url for navigation
    order['back_url'] = '/orders/orders'
    
    # Ensure cake_image is set for the template
    if 'cake_image' not in order:
        order['cake_image'] = order.get('image_url', 'images/cake-placeholder.jpg')
    
    return render_template('customer/order_detail.html', order=order)
