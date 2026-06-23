"""
About page routes for Himi's Cake Creations
"""

from flask import Blueprint, render_template

about_bp = Blueprint('about', __name__)

@about_bp.route('/about')
def about():
    """About page"""
    about_content = {
        'story': """Welcome to Himi's Cake Creations, where every cake tells a story!
        
Founded with a passion for baking and a vision to create memorable celebrations, Himi's Cake Creations has been serving delicious, handcrafted cakes for over 5 years.

Our journey began in a small kitchen with a simple mission - to bring joy through the art of baking. Today, we are proud to be one of the most loved cake destinations in the region.""",
        
        'mission': """To create exceptional cakes that not only satisfy taste buds but also create lasting memories for every celebration.""",
        
        'values': [
            {'title': 'Quality First', 'description': 'We use only the finest ingredients', 'icon': 'fa-star'},
            {'title': 'Custom Creations', 'description': 'Every cake is uniquely designed', 'icon': 'fa-paint-brush'},
            {'title': 'Freshness Guaranteed', 'description': 'Baked fresh for every order', 'icon': 'fa-heart'},
            {'title': 'Customer Satisfaction', 'description': 'Your happiness is our priority', 'icon': 'fa-smile'}
        ],
        
        'chef': {
            'name': 'Himanshi',
            'title': 'Master Baker & Founder',
            'bio': 'With over 7 years of experience in pastry arts, we bring magic to every cake we create. From personalized designs to carefully selected flavors, each creation is made with love, precision, and premium ingredients to turn special moments into sweet memories.',
            'experience': '7+ Years',
            'specialty': 'Custom Designer Cakes',
            'instagram': 'https://www.instagram.com/__himis_cake_creations__/'
        },
        
        'statistics': [
            {'number': '5+', 'label': 'Years Experience', 'icon': 'fa-calendar'},
            {'number': '1000+', 'label': 'Cakes Delivered', 'icon': 'fa-birthday-cake'},
            {'number': '500+', 'label': 'Happy Clients', 'icon': 'fa-users'},
            {'number': '50+', 'label': 'Unique Flavors', 'icon': 'fa-ice-cream'}
        ],
        
        'testimonials': [
            {
                'name': 'Priya Sharma',
                'event': 'Birthday Party',
                'rating': 5,
                'comment': 'The most beautiful cake I have ever seen! Himanshi understood exactly what I wanted and delivered beyond my expectations. The taste was absolutely divine!'
            },
            {
                'name': 'Rahul Verma',
                'event': 'Wedding Reception',
                'rating': 5,
                'comment': 'Our wedding cake was a masterpiece! Every guest complimented it. The attention to detail was incredible. Thank you for making our special day even more memorable!'
            },
            {
                'name': 'Anjali Patel',
                'event': 'Anniversary Celebration',
                'rating': 5,
                'comment': 'Ordered a custom anniversary cake and it was perfect! Fresh, delicious, and beautifully designed. Will definitely order again!'
            }
        ]
    }
    
    return render_template('about.html', about=about_content)
