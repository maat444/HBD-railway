import smtplib
from email.mime.text import MIMEText
import random
import os

class EmailOTPService:
    def __init__(self):
        # Configuración del servidor SMTP de Gmail
        self.smtp_server = "smtp.gmail.com"
        self.smtp_port = 587
        self.sender_email = os.environ.get('GMAIL_ADDRESS')
        self.sender_password = os.environ.get('GMAIL_APP_PASSWORD')  # Contraseña de aplicación de Gmail

    def generate_code(self):
        """Genera un código de 6 dígitos"""
        return str(random.randint(100000, 999999))

    def send_verification_code(self, to_email):
        """Envía el código por correo electrónico"""
        code = self.generate_code()
        
        try:
            # Crear mensaje
            msg = MIMEText(f'Tu código de verificación para UNIVERSOMAAT444 es: {code}')
            msg['Subject'] = 'Código de Verificación - Panel Admin'
            msg['From'] = self.sender_email
            msg['To'] = to_email

            # Enviar correo
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.send_message(msg)

            return code
        except Exception as e:
            print(f"Error enviando email: {str(e)}")
            return None
