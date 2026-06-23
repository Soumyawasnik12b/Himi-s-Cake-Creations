"""
Home page routes for Himi's Cake Creations
"""

from flask import Blueprint, render_template
import utils

home_bp = Blueprint('home', __name__)

@home_bp.route('/')
def index():
    """Home page - Landing page with cupcakes section and ordering flow"""

    # Load real data
    all_cakes = utils.load_cakes()
    
    cupcakes = [c for c in all_cakes if c.get('category') == 'cupcakes']
    pastries = [c for c in all_cakes if c.get('category') == 'pastries'][:6]
    
    # Featured cakes - ALL real cakes from main categories (complete collection)
    featured_cakes = [c for c in all_cakes if c.get('category') in ['birthday', 'wedding', 'anniversary', 'festive']]
    
    # Fallback only if no real cakes found at all
    if not featured_cakes:
        fallback_cakes = [
            {'id': 'fc1', 'name': 'Royal Chocolate Truffle', 'category': 'birthday', 'price': 850, 'description': 'Rich dark chocolate ganache', 'image': ''},
            {'id': 'fc2', 'name': 'Vanilla Bean Dream', 'category': 'birthday', 'price': 650, 'description': 'Classic vanilla with Madagascar beans', 'image': ''}
        ]
        featured_cakes = fallback_cakes
    
    # Static content
    testimonials = [
        {'name': 'Priya Sharma', 'message': 'Perfect custom design for daughters birthday!', 'rating': 5},
        {'name': 'Rahul Verma', 'message': 'Excellent service and quality.', 'rating': 5},
        {'name': 'Anjali Patel', 'message': 'Made our wedding special with beautiful tier cake.', 'rating': 5}
    ]
    
    why_choose_us = [
        {'icon': 'fas fa-carrot', 'title': 'Fresh Ingredients', 'description': 'Finest, freshest ingredients'},
        {'icon': 'fas fa-wand-magic-sparkles', 'title': 'Custom Designs', 'description': 'Your vision brought to life'},
        {'icon': 'fas fa-truck-fast', 'title': 'Free Delivery', 'description': 'Free above ₹500 in city'},
        {'icon': 'fas fa-medal', 'title': 'Quality Guaranteed', 'description': '100% satisfaction'}
    ]
    
    return render_template('index.html',
                         featured_cakes=featured_cakes,
                         cupcakes=cupcakes,
                         pastries=pastries,
                         testimonials=testimonials,
                         why_choose_us=why_choose_us)
