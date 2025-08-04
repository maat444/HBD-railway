import stripe
from flask import Blueprint, jsonify, request
from .models import Product, Order
from . import db

store = Blueprint('store', __name__)

stripe.api_key = 'tu_clave_secreta_stripe'

@store.route('/create-payment-intent', methods=['POST'])
def create_payment():
    try:
        data = request.json
        product = Product.query.get(data['product_id'])
        
        intent = stripe.PaymentIntent.create(
            amount=int(product.price * 100),  # Stripe usa centavos
            currency='eur',
            metadata={'product_id': product.id}
        )
        
        return jsonify({
            'clientSecret': intent.client_secret,
            'product': {
                'title': product.title,
                'price': product.price
            }
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@store.route('/webhook', methods=['POST'])
def webhook():
    event = None
    payload = request.data
    sig_header = request.headers['STRIPE_SIGNATURE']

    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, 'tu_clave_webhook_stripe'
        )
    except Exception as e:
        return jsonify({'error': str(e)}), 400

    if event['type'] == 'payment_intent.succeeded':
        payment_intent = event['data']['object']
        handle_successful_payment(payment_intent)

    return jsonify({'status': 'success'})

def handle_successful_payment(payment_intent):
    product_id = payment_intent['metadata']['product_id']
    order = Order(
        product_id=product_id,
        payment_intent_id=payment_intent['id'],
        amount=payment_intent['amount'] / 100,
        status='completed'
    )
    db.session.add(order)
    db.session.commit()
