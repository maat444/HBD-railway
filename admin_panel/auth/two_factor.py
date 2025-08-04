from flask import session
import pyotp
import qrcode
import uuid

class TwoFactorAuth:
    def __init__(self):
        self.totp = pyotp.TOTP(pyotp.random_base32())
    
    def generate_qr(self, admin_email):
        """Genera código QR para Google Authenticator"""
        provisioning_uri = self.totp.provisioning_uri(
            admin_email, 
            issuer_name="Panel Admin UNIVERSOMAAT444"
        )
        qr = qrcode.make(provisioning_uri)
        qr.save(f"static/2fa/{uuid.uuid4()}.png")
        return provisioning_uri
    
    def verify_code(self, code):
        """Verifica el código 2FA"""
        return self.totp.verify(code)
