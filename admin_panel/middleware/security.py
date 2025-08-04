from functools import wraps
from flask import request, abort, current_app, g
from datetime import datetime, timedelta
import jwt
import ipaddress
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('security_middleware')

class SecurityMiddleware:
    def __init__(self, app=None):
        self.app = app
        if app is not None:
            self.init_app(app)

    def init_app(self, app):
        self.app = app
        # Configuración por defecto
        app.config.setdefault('SECURE_SCHEME', 'https')
        app.config.setdefault('JWT_EXPIRATION_DELTA', timedelta(hours=1))
        app.config.setdefault('ALLOWED_IPS', ['127.0.0.1'])
        app.config.setdefault('MAX_ATTEMPTS', 3)
        app.config.setdefault('BLOCK_TIME', 300)  # 5 minutos

        # Registro de intentos fallidos
        self.login_attempts = {}

    def require_secure_connection(self, f):
        """Asegura que la conexión use HTTPS"""
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not request.is_secure and not self.app.debug:
                logger.warning(f"Intento de acceso inseguro desde {request.remote_addr}")
                return abort(403, description="Se requiere conexión segura")
            return f(*args, **kwargs)
        return decorated_function

    def verify_token(self, f):
        """Verifica el token JWT"""
        @wraps(f)
        def decorated_function(*args, **kwargs):
            token = request.headers.get('X-Admin-Token')
            if not token:
                return abort(401, description="Token no proporcionado")
            
            try:
                decoded = jwt.decode(
                    token, 
                    self.app.config['JWT_SECRET_KEY'],
                    algorithms=["HS256"]
                )
                g.user_id = decoded['sub']
            except jwt.ExpiredSignatureError:
                return abort(401, description="Token expirado")
            except jwt.InvalidTokenError:
                return abort(401, description="Token inválido")
            
            return f(*args, **kwargs)
        return decorated_function

    def check_ip_whitelist(self, allowed_ips=None):
        """Verifica IP contra lista blanca"""
        def decorator(f):
            @wraps(f)
            def decorated_function(*args, **kwargs):
                ip_list = allowed_ips or self.app.config['ALLOWED_IPS']
                client_ip = request.remote_addr

                # Permitir rangos de IP
                for allowed_ip in ip_list:
                    try:
                        network = ipaddress.ip_network(allowed_ip)
                        if ipaddress.ip_address(client_ip) in network:
                            return f(*args, **kwargs)
                    except ValueError:
                        continue

                logger.warning(f"Intento de acceso desde IP no permitida: {client_ip}")
                return abort(403, description="IP no autorizada")
            return decorated_function
        return decorator

    def rate_limit(self, f):
        """Control de intentos de acceso"""
        @wraps(f)
        def decorated_function(*args, **kwargs):
            ip = request.remote_addr
            current_time = datetime.now()
            
            if ip in self.login_attempts:
                attempts, block_until = self.login_attempts[ip]
                
                if block_until > current_time:
                    return abort(429, description="Demasiados intentos. Intente más tarde.")
                
                if attempts >= self.app.config['MAX_ATTEMPTS']:
                    block_until = current_time + timedelta(seconds=self.app.config['BLOCK_TIME'])
                    self.login_attempts[ip] = (0, block_until)
                    return abort(429, description="Demasiados intentos. Intente más tarde.")
                
                self.login_attempts[ip] = (attempts + 1, block_until)
            else:
                self.login_attempts[ip] = (1, current_time)
            
            return f(*args, **kwargs)
        return decorated_function

    def generate_token(self, user_id):
        """Genera un nuevo token JWT"""
        payload = {
            'sub': user_id,
            'iat': datetime.utcnow(),
            'exp': datetime.utcnow() + self.app.config['JWT_EXPIRATION_DELTA']
        }
        return jwt.encode(
            payload,
            self.app.config['JWT_SECRET_KEY'],
            algorithm='HS256'
        )

# Ejemplo de uso:
"""
security = SecurityMiddleware(app)

@app.route('/admin/panel')
@security.require_secure_connection
@security.verify_token
@security.check_ip_whitelist()
@security.rate_limit
def protected_route():
    return 'Acceso seguro'
"""
