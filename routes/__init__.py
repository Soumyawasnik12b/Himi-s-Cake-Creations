"""
Routes package for Himi's Cake Creations
Contains all route blueprints organized by feature
"""

from .home import home_bp
from .gallery import gallery_bp
from .customize import customize_bp
from .order import order_bp
from .admin import admin_bp
from .contact import contact_bp
from .about import about_bp
from .faq import faq_bp
from .api import api_bp
from .auth import auth_bp
from .orders import orders_bp
from .customer import customer_bp

__all__ = [

    'home_bp', 
    'gallery_bp', 
    'customize_bp', 
    'order_bp', 
    'admin_bp',
    'contact_bp',
    'about_bp',
    'faq_bp',
    'api_bp',
    'auth_bp',
    'orders_bp',
    'customer_bp'
]
