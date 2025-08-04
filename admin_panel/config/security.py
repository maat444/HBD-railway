import os
from datetime import timedelta

class SecurityConfig:
    # Claves secretas almacenadas como variables de entorno
    SECRET_KEY = os.environ.get('ADMIN_SECRET_KEY')
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY')
    
    # Configuración de sesión
    SESSION_TYPE = 'filesystem'
    SESSION_PERMANENT = True
    PERMANENT_SESSION_LIFETIME = timedelta(hours=1)
    
    # Configuración de seguridad
    SECURITY_PASSWORD_SALT = os.environ.get('PASSWORD_SALT')
    SECURITY_PASSWORD_HASH = 'pbkdf2_sha512'
    SECURITY_PASSWORD_LENGTH_MIN = 12
    
    # Restricciones de acceso
    ALLOWED_IPS = ['192.168.1.100']  # IPs permitidas
    ADMIN_DOMAIN = 'admin.tusitio.com'  # Dominio separado
    
    # Rate limiting
    RATELIMIT_DEFAULT = "30/hour"
    RATELIMIT_STORAGE_URL = "redis://localhost:6379/0"
