from functools import wraps
from flask import request, abort, current_app
from flask_login import current_user
import ipaddress
import jwt

def require_secure_connection(f):
    """Asegura que la conexión sea HTTPS"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not request.is_secure and not request.environ.get('HTTP_X_FORWARDED_PROTO', 'http') == 'https':
            return abort(403, description="Se requiere HTTPS")
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    """Verifica que el usuario sea administrador"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            return abort(403, description="Se requieren permisos de administrador")
        return f(*args, **kwargs)
    return decorated_function

def check_ip_whitelist(allowed_ips=None):
    """Verifica que la IP esté en la lista blanca"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if allowed_ips is None:
                return f(*args, **kwargs)
            
            client_ip = request.remote_addr
            if client_ip not in allowed_ips:
                return abort(403, description="IP no autorizada")
            return f(*args, **kwargs)
        return decorated_function
    return decorator

# Ejemplo de uso:
"""
@app.route('/admin/panel')
@require_secure_connection
@admin_required
@check_ip_whitelist(['127.0.0.1', '192.168.1.100'])
def admin_panel():
    return render_template('admin/panel.html')
"""
