from flask import Blueprint, render_template, request, redirect, url_for, current_app
import paypalrestsdk
from ..models import db, Order, Product  # Cambiado para usar importación relativa

paypal_bp = Blueprint('payment', __name__)

# Configurar PayPal
paypalrestsdk.configure({
    "mode": "sandbox",  # Cambiar a "live" en producción
    "client_id": "tu_client_id_de_paypal",
    "client_secret": "tu_client_secret_de_paypal"
})

@paypal_bp.route('/checkout/<product_id>')
def checkout(product_id):
    product = Product.query.get_or_404(product_id)
    return render_template('store/checkout_paypal.html',
        product=product,
        paypal_client_id=current_app.config['PAYPAL_CLIENT_ID']
    )

@paypal_bp.route('/success')
def success():
    try:
        order_id = request.args.get('orderID')
        payment = paypalrestsdk.Payment.find(order_id)
        
        if payment.state == 'approved':
            order = Order(
                payment_id=order_id,
                status='completed',
                amount=float(payment.transactions[0].amount.total)
            )
            db.session.add(order)
            db.session.commit()
            
            return render_template('store/success.html', order_id=order_id)
        
        return redirect(url_for('payment.error'))
    except Exception as e:
        current_app.logger.error(f"Error en el proceso de pago: {str(e)}")
        return redirect(url_for('payment.error'))

@paypal_bp.route('/error')
def error():
    return render_template('store/error.html')
