"""
Contact page routes for Himi's Cake Creations
"""

from flask import Blueprint, render_template, request, jsonify

contact_bp = Blueprint('contact', __name__)

# Contact information
CONTACT_INFO = {
    'phone': '+91 9131155097',
    'whatsapp': '9131155097',
    'email': 'soumyawasnik12b@gmail.com',
    'address': 'Street 5A, House Number 58, Vidyut Nagar, Durg - 491001',
    'business_hours': {
        'monday': '9:00 AM - 8:00 PM',
        'tuesday': '9:00 AM - 8:00 PM',
        'wednesday': '9:00 AM - 8:00 PM',
        'thursday': '9:00 AM - 8:00 PM',
        'friday': '9:00 AM - 8:00 PM',
        'saturday': '9:00 AM - 9:00 PM',
        'sunday': '10:00 AM - 6:00 PM'
    },
    'social_media': {
        'facebook': 'https://facebook.com/himiscakes',
        'instagram': 'https://instagram.com/himiscakes',
        'twitter': 'https://twitter.com/himiscakes'
    }
}

@contact_bp.route('/contact')
def contact():
    """Contact page"""
    return render_template('contact.html', contact=CONTACT_INFO)

@contact_bp.route('/contact/submit', methods=['POST'])
def submit_contact():
    """Handle contact form submission"""
    name = request.form.get('name')
    email = request.form.get('email')
    phone = request.form.get('phone')
    subject = request.form.get('subject')
    message = request.form.get('message')
    
    # In production, save to database and/or send email
    # For now, just acknowledge
    
    return jsonify({
        'success': True,
        'message': 'Thank you for contacting us! We will get back to you soon.'
    })
