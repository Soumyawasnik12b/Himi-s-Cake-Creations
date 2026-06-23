"""
Custom Cake Builder routes for Himi's Cake Creations
Allows customers to design their custom cakes with live preview
"""

from flask import Blueprint, render_template, request, jsonify, session, current_app
from datetime import datetime, date, timedelta
import os
import uuid
from werkzeug.utils import secure_filename
from utils import auth_required


customize_bp = Blueprint('customize', __name__)

# Allowed extensions for file uploads
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Cake customization options
CAKE_OPTIONS = {
    'types': [
        {'id': 'round', 'name': 'Round', 'icon': '⭕'},
        {'id': 'square', 'name': 'Square', 'icon': '⬜'},
        {'id': 'heart', 'name': 'Heart', 'icon': '❤️'},
        {'id': 'oval', 'name': 'Oval', 'icon': '🥚'},
        {'id': 'sheet', 'name': 'Sheet Cake', 'icon': '📐'}
    ],
    'flavours': [
        {'id': 'vanilla', 'name': 'Vanilla', 'price': 0, 'color': '#FFF8DC'},
        {'id': 'chocolate', 'name': 'Chocolate', 'price': 50, 'color': '#8B4513'},
        {'id': 'butterscotch', 'name': 'Butterscotch', 'price': 100, 'color': '#FFA500'},
        {'id': 'redvelvet', 'name': 'Red Velvet', 'price': 150, 'color': '#DC143C'},
        {'id': 'blackforest', 'name': 'Black Forest', 'price': 100, 'color': '#4A0E0E'},
        {'id': 'mango', 'name': 'Mango', 'price': 80, 'color': '#FFD700'},
        {'id': 'strawberry', 'name': 'Strawberry', 'price': 80, 'color': '#FF6B6B'},
        {'id': 'pineapple', 'name': 'Pineapple', 'price': 60, 'color': '#FFE135'},
        {'id': 'blueberry', 'name': 'Blueberry', 'price': 100, 'color': '#4F86F7'},
        {'id': 'coffee', 'name': 'Coffee Walnut', 'price': 120, 'color': '#6F4E37'},
        {'id': 'nutella', 'name': 'Nutella', 'price': 150, 'color': '#8B5A2B'},
        {'id': 'rasmalai', 'name': 'Rasmalai', 'price': 200, 'color': "#EFF0AA"}
    ],
    'fillings': [
        {'id': 'buttercream', 'name': 'Butter Cream', 'price': 0},
        {'id': 'chocolateganache', 'name': 'Chocolate Ganache', 'price': 80},
        {'id': 'whippedcream', 'name': 'Whipped Cream', 'price': 50},
        {'id': 'creamcheese', 'name': 'Cream Cheese', 'price': 100},
        {'id': 'fruitcustard', 'name': 'Fruit & Custard', 'price': 120}
    ],
    'designs': [
        {'id': 'simple', 'name': 'Simple', 'description': 'Basic decoration', 'price': 0},
        {'id': 'elegant', 'name': 'Elegant', 'description': 'Professional piping', 'price': 150},
        {'id': 'premium', 'name': 'Premium', 'description': 'Designer touches', 'price': 300},
        {'id': 'ultra', 'name': 'Ultra Custom', 'description': 'Full custom design', 'price': 500}
    ],
    'events': [
        {'id': 'birthday', 'name': 'Birthday', 'icon': '🎂'},
        {'id': 'wedding', 'name': 'Wedding', 'icon': '💒'},
        {'id': 'anniversary', 'name': 'Anniversary', 'icon': '💕'},
        {'id': 'baby shower', 'name': 'Baby Shower', 'icon': '👶'},
        {'id': 'graduation', 'name': 'Graduation', 'icon': '🎓'},
        {'id': 'corporate', 'name': 'Corporate Event', 'icon': '🏢'},
        {'id': 'other', 'name': 'Other', 'icon': '🎉'}
    ],
    'sizes': [
        {'id': '0.5', 'name': '0.5 Pound', 'servings': 4, 'price': 0},
        {'id': '1', 'name': '1 Pound', 'servings': 8, 'price': 100},
        {'id': '1.5', 'name': '1.5 Pound', 'servings': 12, 'price': 150},
        {'id': '2', 'name': '2 Pound', 'servings': 16, 'price':250},
        {'id': '2.5', 'name': '2.5 Pound', 'servings': 20, 'price': 350},
        {'id': '3', 'name': '3 Pound', 'servings': 24, 'price': 400},
        {'id': '4', 'name': '4 Pound', 'servings': 32, 'price': 500},
        {'id': '5', 'name': '5 Pound', 'servings': 40, 'price': 600}
    ],
    'tiers': [
        {'id': 'single', 'name': 'Single Tier', 'price': 0, 'description': 'Classic single layer cake'},
        {'id': 'double', 'name': '2 Tier', 'price': 500, 'description': 'Elegant two-tier design'},
        {'id': 'triple', 'name': '3 Tier', 'price': 1200, 'description': 'Premium three-tier cake'},
        {'id': 'quad', 'name': '4 Tier', 'price': 2200, 'description': 'Luxury four-tier masterpiece'}
    ]
}

# AI Design suggestions based on keywords
AI_DESIGN_SUGGESTIONS = {
    'floral': [
        {'design': 'elegant', 'description': 'Fresh flower arrangements on buttercream', 'price': 150},
        {'design': 'premium', 'description': 'Sugar flower cascade with edible pearls', 'price': 300}
    ],
    'butterfly': [
        {'design': 'elegant', 'description': 'Butterfly motifs with hand-painted details', 'price': 150},
        {'design': 'premium', 'description': '3D butterfly topper with edible wings', 'price': 300}
    ],
    'unicorn': [
        {'design': 'premium', 'description': 'Unicorn silhouette with rainbow layers', 'price': 300},
        {'design': 'ultra', 'description': '3D unicorn topper with gold accents', 'price': 500}
    ],
    'princess': [
        {'design': 'premium', 'description': 'Disney princess themed with crown topper', 'price': 300},
        {'design': 'ultra', 'description': 'Tiered princess castle with edible figures', 'price': 500}
    ],
    'superhero': [
        {'design': 'premium', 'description': 'Superhero logo with comic style design', 'price': 300},
        {'design': 'ultra', 'description': '3D superhero figure topper', 'price': 500}
    ],
    'minion': [
        {'design': 'premium', 'description': 'Minion themed with yellow-blue design', 'price': 300},
        {'design': 'ultra', 'description': '3D minion characters as toppers', 'price': 500}
    ],
    'elegant': [
        {'design': 'elegant', 'description': 'Minimalist design with gold drip', 'price': 150},
        {'design': 'premium', 'description': 'Ruffled layers with metallic accents', 'price': 300}
    ],
    'rustic': [
        {'design': 'elegant', 'description': 'Naked cake style with fresh fruits', 'price': 150},
        {'design': 'premium', 'description': 'Semi-naked with rustic flower arrangements', 'price': 300}
    ],
    'modern': [
        {'design': 'elegant', 'description': 'Geometric patterns with sharp lines', 'price': 150},
        {'design': 'premium', 'description': 'Abstract watercolor effect with gold leaf', 'price': 300}
    ],
    'vintage': [
        {'design': 'elegant', 'description': 'Lace patterns with pearl accents', 'price': 150},
        {'design': 'premium', 'description': 'Vintage floral hand-painted details', 'price': 300}
    ]
}

# Default suggestions for unknown keywords
DEFAULT_SUGGESTIONS = [
    {'design': 'elegant', 'description': 'Classic elegant design with piping', 'price': 150},
    {'design': 'premium', 'description': 'Designer touch with premium decorations', 'price': 300}
]

@customize_bp.route('/customize')
def customize():
    """Custom cake builder page"""
    return render_template('customize.html', options=CAKE_OPTIONS)

@customize_bp.route('/customize/preview')
def customize_preview():
    """Get live preview of custom cake"""
    cake_type = request.args.get('type', 'round')
    flavour = request.args.get('flavour', 'vanilla')
    filling = request.args.get('filling', 'buttercream')
    design = request.args.get('design', 'simple')
    size = request.args.get('size', '1')
    message = request.args.get('message', '')
    
    # Find selected options
    selected_flavour = next((f for f in CAKE_OPTIONS['flavours'] if f['id'] == flavour), CAKE_OPTIONS['flavours'][0])
    selected_filling = next((f for f in CAKE_OPTIONS['fillings'] if f['id'] == filling), CAKE_OPTIONS['fillings'][0])
    selected_design = next((d for d in CAKE_OPTIONS['designs'] if d['id'] == design), CAKE_OPTIONS['designs'][0])
    selected_size = next((s for s in CAKE_OPTIONS['sizes'] if s['id'] == size), CAKE_OPTIONS['sizes'][1])
    selected_type = next((t for t in CAKE_OPTIONS['types'] if t['id'] == cake_type), CAKE_OPTIONS['types'][0])
    
    # Calculate price
    base_price = 600
    size_multiplier = float(size)
    price = int((base_price + selected_flavour['price'] + selected_filling['price'] + selected_design['price']) * size_multiplier)
    
    return jsonify({
        'cake_type': selected_type,
        'flavour': selected_flavour,
        'filling': selected_filling,
        'design': selected_design,
        'size': selected_size,
        'message': message,
        'price': price,
        'servings': selected_size['servings']
    })

@customize_bp.route('/customize/ai-suggestions')
def ai_suggestions():
    """AI-powered cake suggestions based on event"""
    event = request.args.get('event', 'birthday')

    # AI Logic - Suggest cakes based on event
    suggestions = []

    if event == 'birthday':
        suggestions = [
            {'flavour': 'chocolate', 'design': 'simple', 'size': '1', 'reason': 'Classic birthday choice'},
            {'flavour': 'vanilla', 'design': 'elegant', 'size': '1', 'reason': 'Perfect for kids birthday'}
        ]
    elif event == 'wedding':
        suggestions = [
            {'flavour': 'redvelvet', 'design': 'ultra', 'size': '3', 'reason': 'Classic wedding elegance'},
            {'flavour': 'butterscotch', 'design': 'ultra', 'size': '4', 'reason': 'Rich wedding cake'}
        ]
    elif event == 'anniversary':
        suggestions = [
            {'flavour': 'redvelvet', 'design': 'premium', 'size': '1.5', 'reason': 'Romantic choice for couples'},
            {'flavour': 'chocolate', 'design': 'elegant', 'size': '1', 'reason': 'Sweet celebration'}
        ]
    else:
        suggestions = [
            {'flavour': 'mango', 'design': 'elegant', 'size': '1.5', 'reason': 'Fresh and delightful'},
            {'flavour': 'strawberry', 'design': 'simple', 'size': '2', 'reason': 'Light option'}
        ]

    return jsonify({
        'suggestions': suggestions,
        'event': event
    })

@customize_bp.route('/customize/upload-reference', methods=['POST'])
def upload_reference():
    """Handle reference image upload"""
    if 'reference_image' not in request.files:
        return jsonify({'success': False, 'error': 'No file uploaded'})
    
    file = request.files['reference_image']
    
    if file.filename == '':
        return jsonify({'success': False, 'error': 'No file selected'})
    
    if file and allowed_file(file.filename):
        # Generate unique filename
        filename = f"ref_{uuid.uuid4().hex}_{secure_filename(file.filename)}"
        
        # Create uploads directory if it doesn't exist
        upload_folder = current_app.config.get('UPLOAD_FOLDER', 'uploads')
        os.makedirs(upload_folder, exist_ok=True)
        
        # Save file
        filepath = os.path.join(upload_folder, filename)
        file.save(filepath)
        
        # Store in session for later use
        session['reference_image'] = filename
        
        return jsonify({
            'success': True,
            'filename': filename,
            'url': f"/{upload_folder}/{filename}"
        })
    
    return jsonify({'success': False, 'error': 'Invalid file type'})

@customize_bp.route('/customize/ai-design-generator', methods=['POST'])
def ai_design_generator():
    """AI-powered design suggestion based on user's description"""
    data = request.get_json()
    description = data.get('description', '').lower()
    event = data.get('event', 'birthday')
    
    # Find matching keywords
    suggestions = []
    found_keyword = None
    
    for keyword, designs in AI_DESIGN_SUGGESTIONS.items():
        if keyword in description:
            found_keyword = keyword
            suggestions = designs
            break
    
    # If no keyword found, use default suggestions
    if not suggestions:
        suggestions = DEFAULT_SUGGESTIONS.copy()
        found_keyword = "custom"
    
    # Add event-specific suggestions
    if event == 'wedding':
        suggestions.extend([
            {'design': 'ultra', 'description': 'Multi-tier wedding cake with floral cascade', 'price': 500},
            {'design': 'ultra', 'description': 'Elegant white wedding with pearl accents', 'price': 500}
        ])
    elif event == 'birthday':
        suggestions.extend([
            {'design': 'premium', 'description': 'Fun birthday theme with colorful decorations', 'price': 300}
        ])
    
    return jsonify({
        'success': True,
        'keyword': found_keyword,
        'suggestions': suggestions,
        'message': f"Based on your description: '{description}', here are some design ideas!"
    })

@customize_bp.route('/customize/generate-image', methods=['POST'])
def generate_ai_image():
    """Generate AI image using DALL-E based on user's cake description"""
    try:
        data = request.get_json()
        description = data.get('description', '')
        flavour = data.get('flavour', 'chocolate')
        design_level = data.get('design_level', 'elegant')
        
        # Build the prompt for DALL-E
        prompt = f"A beautiful custom {flavour} cake, {design_level} design style, {description}, professional food photography, soft lighting, white background, high quality, appetizing"
        
        # Try to import openai and generate image
        try:
            from openai import OpenAI
            
            # Get API key from environment or config
            api_key = os.environ.get('OPENAI_API_KEY', '')
            
            if not api_key or api_key == 'your-openai-api-key-here':
                # Return placeholder if no API key configured
                return jsonify({
                    'success': False,
                    'error': 'AI image generation not configured. Please add your OpenAI API key to enable this feature.',
                    'configured': False
                })
            
            client = OpenAI(api_key=api_key)
            
            response = client.images.generate(
                model="dall-e-3",
                prompt=prompt,
                size="1024x1024",
                quality="standard",
                n=1,
            )
            
            image_url = response.data[0].url
            
            # Save the generated image URL for the order
            session['generated_cake_image'] = image_url
            
            return jsonify({
                'success': True,
                'image_url': image_url,
                'message': 'AI-generated your cake design!'
            })
            
        except ImportError:
            # OpenAI library not installed
            return jsonify({
                'success': False,
                'error': 'AI image generation requires the openai package. Install with: pip install openai',
                'configured': False
            })
        except Exception as e:
            return jsonify({
                'success': False,
                'error': str(e),
                'configured': True
            })
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Error generating image: {str(e)}'
        })

@customize_bp.route('/customize/ai-image-analyzer', methods=['POST'])
def ai_image_analyzer():
    """Analyze uploaded reference image and suggest similar designs"""
    if 'reference_image' not in request.files:
        return jsonify({'success': False, 'error': 'No image uploaded'})
    
    file = request.files['reference_image']
    
    if file.filename == '' or not allowed_file(file.filename):
        return jsonify({'success': False, 'error': 'Invalid image file'})
    
    # Save the image first
    filename = f"ref_{uuid.uuid4().hex}_{secure_filename(file.filename)}"
    upload_folder = current_app.config.get('UPLOAD_FOLDER', 'uploads')
    os.makedirs(upload_folder, exist_ok=True)
    filepath = os.path.join(upload_folder, filename)
    file.save(filepath)
    
    # Simulate AI image analysis (in production, this would use actual AI/ML)
    # Based on common patterns, suggest relevant designs
    suggestions = [
        {
            'design': 'elegant',
            'description': 'Based on your reference image, an elegant design would complement this style',
            'price': 150,
            'match_reason': 'Color palette and style matching'
        },
        {
            'design': 'premium',
            'description': 'A premium design with detailed decorations similar to your reference',
            'price': 300,
            'match_reason': 'Complexity level matching'
        }
    ]
    
    # Store reference for order
    session['reference_image'] = filename
    
    return jsonify({
        'success': True,
        'filename': filename,
        'image_url': f"/{upload_folder}/{filename}",
        'suggestions': suggestions,
        'message': "We've analyzed your reference image! Here are our design suggestions."
    })

@customize_bp.route('/customize/validate', methods=['POST'])
def validate_order():
    """Backend validation for custom cake order"""
    data = request.get_json()
    
    size_lb = float(data.get('size_lb', 0))
    tier = data.get('tier')
    
    # Tier validation rules
    tier_rules = {
        'Single Tier': (0.5, 5.0),
        '2 Tier': (1.5, 5.0),
        '3 Tier': (3.0, 5.0),
        '4 Tier': (5.0, 5.0)
    }
    
    if tier in tier_rules:
        min_lb, max_lb = tier_rules[tier]
        if not (min_lb <= size_lb <= max_lb):
            return jsonify({'valid': False, 'error': f'{tier} requires {min_lb}-{max_lb} lb size'})
    
    # Date validation (min 1 day ahead)
    delivery_date = data.get('delivery_date')
    if delivery_date:
        today = datetime.date.today()
        min_date = today + datetime.timedelta(days=1)
        if datetime.date.fromisoformat(delivery_date) < min_date:
            return jsonify({'valid': False, 'error': 'Delivery date must be at least tomorrow'})
    
    return jsonify({'valid': True})

@customize_bp.route('/api/customize/options')
def get_options():
    """Return all cake options as JSON for dynamic frontend"""
    return jsonify(CAKE_OPTIONS)

@customize_bp.route('/customize/ai-chat', methods=['POST'])
def ai_chat():
    """AI Chat Assistant for cake design help"""
    data = request.get_json()
    message = data.get('message', '').lower()
    
    # Common questions and responses
    responses = {
        'size': "For birthday parties, we recommend: 1-2 pound for 8-16 people, 2-3 pound for 16-24 people. For weddings, we suggest 3-5 pound cakes!",
        'flavour': "Our most popular flavours are Chocolate, Butterscotch, and Red Velvet! For kids' birthdays, Chocolate is always a hit. For weddings, Red Velvet and Vanilla are classic choices.",
        'price': "Our custom cakes start at ₹600 for 1 pound. Additional costs depend on flavour (+₹50-200), design level (+₹0-500), and size. Delivery is free for orders above ₹500!",
        'delivery': "We deliver within the city! Free delivery for orders above ₹500. Delivery slots: Morning (9AM-12PM), Afternoon (12PM-3PM), Evening (3PM-6PM), Night (6PM-8PM).",
        'design': "We offer 4 design levels: Simple (₹0), Elegant (₹150), Premium (₹300), and Ultra Custom (₹500). Tell me more about what style you're looking for!",
        'time': "We need at least 24 hours notice for custom orders. For wedding cakes, we recommend 3-5 days advance booking!",
        'allergy': "We offer eggless options for all our cakes! Please mention any allergies in the special instructions and we'll accommodate.",
        'default': "I'd be happy to help you design your perfect cake! Could you tell me more about: 1) What's the occasion? 2) How many guests? 3) Any flavour preferences?"
    }
    
    # Find relevant response
    response = responses['default']
    for key, text in responses.items():
        if key in message:
            response = text
            break
    
    return jsonify({
        'success': True,
        'response': response,
        'suggestions': [
            "Tell me about the occasion",
            "What size cake do I need?",
            "What are your popular flavours?"
        ]
    })

