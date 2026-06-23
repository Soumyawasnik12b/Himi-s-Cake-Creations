"""
API routes for Himi's Cake Creations
AI-powered features and price calculations
"""

from flask import Blueprint, render_template, request, jsonify
import random

api_bp = Blueprint('api', __name__)

# AI-powered cake recommendations
@api_bp.route('/api/ai/recommend')
def ai_recommend():
    """AI-powered cake recommendations based on user preferences"""
    event = request.args.get('event', 'birthday')
    budget = int(request.args.get('budget', 1000))
    guests = int(request.args.get('guests', 10))
    flavour_preference = request.args.get('flavour', '')
    
    # AI Logic for recommendations
    recommendations = []
    
    # Base recommendations by event
    event_recommendations = {
        'birthday': [
            {'name': 'Chocolate Truffle', 'flavour': 'chocolate', 'design': 'premium', 'base_price': 850},
            {'name': 'Rainbow Delight', 'flavour': 'vanilla', 'design': 'elegant', 'base_price': 750},
            {'name': 'Red Velvet Royale', 'flavour': 'redvelvet', 'design': 'premium', 'base_price': 950},
            {'name': 'Unicorn Dream', 'flavour': 'vanilla', 'design': 'ultra', 'base_price': 1200}
        ],
        'wedding': [
            {'name': 'White Wedding Elegance', 'flavour': 'vanilla', 'design': 'ultra', 'base_price': 3000},
            {'name': 'Floral Fantasy', 'flavour': 'butterscotch', 'design': 'ultra', 'base_price': 3500},
            {'name': 'Gold Rush', 'flavour': 'chocolate', 'design': 'ultra', 'base_price': 4000}
        ],
        'anniversary': [
            {'name': 'Love Forever', 'flavour': 'redvelvet', 'design': 'premium', 'base_price': 950},
            {'name': 'Golden Celebration', 'flavour': 'butterscotch', 'design': 'ultra', 'base_price': 1200},
            {'name': 'Rose Romance', 'flavour': 'strawberry', 'design': 'elegant', 'base_price': 850}
        ]
    }
    
    # Get base recommendations
    base_list = event_recommendations.get(event, event_recommendations['birthday'])
    
    # Filter by budget
    for cake in base_list:
        size = max(1, guests // 8)
        estimated_price = cake['base_price'] * size
        
        if estimated_price <= budget * 1.2:  # Allow 20% over budget
            recommendations.append({
                **cake,
                'size': f"{size} Pound",
                'estimated_price': estimated_price,
                'servings': size * 8,
                'reason': f"Perfect for {event} celebration!"
            })
    
    # Add AI-generated suggestion
    ai_special = {
        'name': "AI Special Recommendation",
        'flavour': flavour_preference if flavour_preference else random.choice(['chocolate', 'butterscotch', 'mango']),
        'design': 'ultra' if budget > 1500 else 'premium',
        'base_price': budget,
        'size': f"{max(1, guests // 8)} Pound",
        'estimated_price': budget,
        'servings': guests,
        'reason': "Our AI picks based on your preferences!"
    }
    
    recommendations.append(ai_special)
    
    return jsonify({
        'success': True,
        'recommendations': recommendations[:5],
        'event': event,
        'budget': budget,
        'guests': guests
    })

@api_bp.route('/api/ai/design-suggestions')
def ai_design_suggestions():
    """AI-powered design suggestions"""
    event = request.args.get('event', 'birthday')
    theme = request.args.get('theme', '')
    
    # Design suggestions based on event
    suggestions = {
        'birthday': [
            'Colorful balloon decorations',
            'Sparkler candles',
            'Fondant figurine of favorite character',
            'Edible image with photo',
            'Sprinkles and confetti'
        ],
        'wedding': [
            'Sugar flowers arrangement',
            'Gold leaf accents',
            'Elegant piping patterns',
            'Tiered design with ribbon',
            'Pearl decorations'
        ],
        'anniversary': [
            'Heart-shaped decorations',
            'Rose petal accents',
            'Couple figurine',
            'Romantic message piping',
            'Champagne glaze'
        ]
    }
    
    return jsonify({
        'success': True,
        'suggestions': suggestions.get(event, suggestions['birthday']),
        'event': event
    })

@api_bp.route('/api/price/calculate')
def calculate_price():
    """Calculate cake price based on options"""
    cake_type = request.args.get('type', 'round')
    flavour = request.args.get('flavour', 'vanilla')
    filling = request.args.get('filling', 'buttercream')
    design = request.args.get('design', 'simple')
    size = float(request.args.get('size', 1))
    
    # Base prices
    base_prices = {
        'round': 600,
        'square': 650,
        'heart': 700,
        'oval': 650,
        'sheet': 800
    }
    
    flavour_prices = {
        'vanilla': 0, 'chocolate': 50, 'butterscotch': 100,
        'redvelvet': 150, 'blackforest': 100, 'mango': 80,
        'strawberry': 80, 'pineapple': 60, 'blueberry': 100,
        'coffee': 120, 'nutella': 150, 'rasmalai': 200
    }
    
    filling_prices = {
        'buttercream': 0, 'chocolateganache': 80,
        'whippedcream': 50, 'cream cheese': 100, 'fruitcustard': 120
    }
    
    design_prices = {
        'simple': 0, 'elegant': 150, 'premium': 300, 'ultra': 500
    }
    
    base = base_prices.get(cake_type, 600)
    flavour_price = flavour_prices.get(flavour, 0)
    filling_price = filling_prices.get(filling, 0)
    design_price = design_prices.get(design, 0)
    
    total = int((base + flavour_price + filling_price + design_price) * size)
    
    return jsonify({
        'success': True,
        'price': total,
        'breakdown': {
            'base': base,
            'flavour': flavour_price,
            'filling': filling_price,
            'design': design_price,
            'size_multiplier': size
        }
    })

@api_bp.route('/api/flavours/combine')
def ai_flavour_combinations():
    """AI suggests flavour combinations"""
    base_flavour = request.args.get('base', '')
    
    combinations = {
        'chocolate': [
            {'name': 'Chocolate Hazelnut', 'description': 'Rich chocolate with hazelnut spread'},
            {'name': 'Chocolate Orange', 'description': 'Dark chocolate with orange zest'},
            {'name': 'Chocolate Coffee', 'description': 'Chocolate with espresso kick'}
        ],
        'vanilla': [
            {'name': 'Vanilla Berry', 'description': 'Vanilla with mixed berries'},
            {'name': 'Vanilla Caramel', 'description': 'Classic vanilla with caramel drizzle'},
            {'name': 'Vanilla Rose', 'description': 'Elegant vanilla with rose water'}
        ],
        'butterscotch': [
            {'name': 'Butterscotch Apple', 'description': 'Butterscotch with apple pieces'},
            {'name': 'Butterscotch Walnut', 'description': 'Crunchy walnuts in butterscotch'},
            {'name': 'Butterscotch Toffee', 'description': 'Butterscotch with toffee bits'}
        ]
    }
    
    return jsonify({
        'success': True,
        'combinations': combinations.get(base_flavour, combinations['chocolate'])
    })
