PAYU_CONFIG = {
    'merchantId': 'tu_merchant_id',
    'accountId': 'tu_account_id',
    'apiKey': 'tu_api_key',
    'apiLogin': 'tu_api_login',
    'test': True,  # Cambiar a False en producción
    'url': 'https://sandbox.api.payulatam.com/payments-api/4.0/service.cgi' if True else 'https://api.payulatam.com/payments-api/4.0/service.cgi'
}
