"""
FAQ page routes for Himi's Cake Creations
"""

from flask import Blueprint, render_template

faq_bp = Blueprint('faq', __name__)

@faq_bp.route('/faq')
def faq():
    """FAQ page"""
    faqs = [
        {
            'question': 'How far in advance should I order?',
            'answer': 'We recommend ordering at least 2-3 days in advance for regular cakes. For custom/wedding cakes, please order at least 1 week in advance to ensure availability.'
        },
        {
            'question': 'Do you deliver?',
            'answer': 'Yes! We provide free delivery within 5km for orders above ₹500. For orders below ₹500, a nominal delivery charge of ₹100 applies.'
        },
        {
            'question': 'Can I customize my cake?',
            'answer': 'Absolutely! We offer full customization - from flavour and size to design and decorations. Use our Custom Cake Builder or contact us directly.'
        },
        {
            'question': 'What payment methods do you accept?',
            'answer': 'We accept UPI, Bank Transfer, and all major credit/debit cards. You can also pay via UPI QR code.'
        },
        {
            'question': 'How do I track my order?',
            'answer': 'You will receive order confirmation via WhatsApp. Use your Order ID to track status on our website or contact us directly.'
        },
        {
            'question': 'What is your cancellation policy?',
            'answer': 'Orders can be cancelled 26 hours before the delivery date for full refund. For custom orders, cancellation charges may apply based on work completed.'
        },
        {
            'question': 'Do you bake eggless cakes?',
            'answer': 'Yes! Our Cakes are 100% Eggless.'
        },
        {
            'question': 'How do I store the cake?',
            'answer': 'Keep the cake in the refrigerator. Take the cake out just before cutting to maintain its structure and freshness. Avoid placing near strong-smelling food.'
        }
    ]
    
    return render_template('faq.html', faqs=faqs)
