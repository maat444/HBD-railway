from flask import Blueprint, render_template, request, redirect, url_for, current_app  # Añadido current_app
import hashlib
import uuid
from ..models import db, Product, Order  # Importar los modelos necesarios
from .payu_config import PAYU_CONFIG

payments = Blueprint('payments', __name__)

def get_product(product_id):
    """Obtener producto de la base de datos"""
    try:
        return Product.query.get_or_404(product_id)
    except Exception as e:
        current_app.logger.error(f"Error obteniendo producto: {str(e)}")
        return None

def update_order_status(reference_code, status):
    """Actualizar el estado de la orden"""
    try:
        order = Order.query.filter_by(payment_id=reference_code).first()
        if order:
            order.status = status
            db.session.commit()
            return True
        return False
    except Exception as e:
        current_app.logger.error(f"Error actualizando orden: {str(e)}")
        return False

def generate_signature(reference_code, amount):
    """Genera la firma para PayU"""
    string = f"{PAYU_CONFIG['apiKey']}~{PAYU_CONFIG['merchantId']}~{reference_code}~{amount}~COP"
    return hashlib.md5(string.encode()).hexdigest()

@payments.route('/checkout/<product_id>')
def checkout(product_id):
    product = get_product(product_id)
    if not product:
        return redirect(url_for('error'))
    
    reference_code = str(uuid.uuid4())
    signature = generate_signature(reference_code, product.price)

    # Crear orden pendiente
    order = Order(
        payment_id=reference_code,
        product_id=product.id,
        amount=product.price,
        status='pending'
    )
    db.session.add(order)
    db.session.commit()

    return render_template('store/checkout_payu.html',
        payu_url=PAYU_CONFIG['url'],
        merchant_id=PAYU_CONFIG['merchantId'],
        account_id=PAYU_CONFIG['accountId'],
        product=product,
        reference_code=reference_code,
        signature=signature,
        response_url=url_for('payments.response', _external=True),
        confirmation_url=url_for('payments.confirmation', _external=True)
    )

@payments.route('/response', methods=['POST'])
def response():
    """Maneja la respuesta del pago"""
    if request.form['transactionState'] == '4':  # Pago exitoso
        # Procesar el pago exitoso
        return render_template('store/success.html')
    else:
        # Manejar otros estados
        return render_template('store/failure.html')

@payments.route('/confirmation', methods=['POST'])
def confirmation():
    """Recibe la confirmación de PayU"""
    # Verificar la firma
    signature = request.form.get('signature')
    reference_code = request.form.get('reference_sale')
    amount = request.form.get('value')
    
    calculated_signature = generate_signature(reference_code, amount)
    
    if signature == calculated_signature:
        # Actualizar el estado del pedido
        update_order_status(reference_code, 'completed')
        return 'OK'
    return 'REJECTED', 400
