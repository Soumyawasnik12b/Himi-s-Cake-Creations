
from flask import Blueprint, render_template
customer_bp = Blueprint('customer', __name__, template_folder='templates/customer')

from utils import auth_required, current_user_id, load_orders, user_orders_only

@customer_bp.route('/orders')
@auth_required
def customer_orders():
    """Customer orders page"""
    orders = list(user_orders_only(load_orders(), current_user_id()).values())
    return render_template('customer/orders.html', orders=orders)

@customer_bp.route('/payments')
@auth_required
def payments():
    """Payment history"""
    user_orders = list(user_orders_only(load_orders(), current_user_id()).values())
    
    total_spent = sum(order.get('total_price', 0) for order in user_orders)
    
    return render_template('customer/payments.html', 
                         orders=user_orders,
                         total_spent=total_spent)

@customer_bp.route('/total-spent')
@auth_required
def total_spent():
    """Total spent analytics page"""
    user_orders = list(user_orders_only(load_orders(), current_user_id()).values())
    
    total_spent = sum(order.get('total_price', 0) for order in user_orders)
    monthly_spent = {}
    for order in user_orders:
        month = order.get('order_date', '')[:2]  # MM from date
        monthly_spent[month] = monthly_spent.get(month, 0) + order.get('total_price', 0)
    
    return render_template('customer/total_spent.html', 
                         total_spent=total_spent,
                         monthly_spent=monthly_spent,
                         orders=user_orders)

