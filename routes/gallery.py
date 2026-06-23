"""
Gallery routes for Himi's Cake Creations
Cake browsing and filtering by category
"""

from flask import Blueprint, render_template, request, jsonify

gallery_bp = Blueprint('gallery', __name__)

import utils

# Load elite cakes from JSON data
CAKES = utils.load_cakes()


def _get_cakes():
    """Reload cakes fresh on every call - no caching"""
    return utils.load_cakes()


def _get_by_category(category):
    """Filter flat list by category"""
    return [c for c in _get_cakes() if c.get('category') == category]


def _get_categories():
    """Get unique categories from flat list"""
    cakes = _get_cakes()
    return sorted({c.get('category', '') for c in cakes if c.get('category')})


@gallery_bp.route('/custom-box')
def custom_box():
    """Elite cupcakes & pastries hub"""
    cupcakes = _get_by_category('cupcakes')
    pastries = _get_by_category('pastries')
    return render_template('custom-box.html', cupcakes=cupcakes, pastries=pastries)


@gallery_bp.route('/cupcake-customize')
def cupcake_customize():
    """Cupcake mix customizer - add to bucket"""
    cupcakes = _get_by_category('cupcakes')
    pastries = _get_by_category('pastries')
    return render_template('cupcake-customize.html', cupcakes=cupcakes, pastries=pastries)




@gallery_bp.route('/gallery')
def gallery():
    """Main gallery page showing all cakes"""
    category = request.args.get('category', 'all')
    search = request.args.get('search', '')
    
    cakes = _get_cakes()
    
    if category == 'all':
        cakes = list(cakes)
    else:
        cakes = [c for c in cakes if c.get('category') == category]
    
    # Search filtering
    if search:
        cakes = [c for c in cakes if search.lower() in c.get('name', '').lower()]
    
    categories = _get_categories()
    
    return render_template('gallery.html', 
                         cakes=cakes,
                         categories=categories,
                         current_category=category,
                         search=search)

@gallery_bp.route('/cake/<cake_id>')
def cake_detail(cake_id):
    """Individual cake detail page"""
    # Find cake in flat list
    cakes = _get_cakes()
    cake = None
    category = None
    related_cakes = []
    
    for c in cakes:
        if c.get('id') == cake_id:
            cake = c
            category = c.get('category', '')
            related_cakes = [x for x in cakes if x.get('category') == category and x.get('id') != cake_id][:4]
            break
    
    if not cake:
        return "Cake not found", 404
    
    pack_size = utils.get_pack_size(category, cake)
    
    # Calculate prices for different sizes (cakes only)
    prices = {}
    if pack_size is None:  # Regular cakes - size pricing
        base_price = cake.get('price', 0)
        prices = {
            '0.5': base_price // 2,
            '1': base_price,
            '1.5': int(base_price * 1.4),
            '2': int(base_price * 1.8),
            '2.5': int(base_price * 2.2),
            '3': int(base_price * 2.6)
        }
    
    return render_template('cake_detail_fixed.html',
                         cake=cake,
                         category=category,
                         related_cakes=related_cakes,
                         prices=prices,
                         pack_size=pack_size)

