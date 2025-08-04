from twilio.rest import Client
import os
import random

class SMSService:
    def __init__(self):
        # Credenciales de Twilio (configura estas variables de entorno)
        self.account_sid = os.environ.get('TWILIO_ACCOUNT_SID')
        self.auth_token = os.environ.get('TWILIO_AUTH_TOKEN')
        self.from_number = os.environ.get('TWILIO_PHONE_NUMBER')
        self.client = Client(self.account_sid, self.auth_token)

    def generate_code(self):
        """Genera un código de 6 dígitos"""
        return str(random.randint(100000, 999999))

    def send_verification_code(self, to_number):
        """Envía el código por SMS"""
        code = self.generate_code()
        
        try:
            message = self.client.messages.create(
                body=f'Tu código de verificación para UNIVERSOMAAT444 es: {code}',
                from_=self.from_number,
                to=to_number
            )
            return code
        except Exception as e:
            print(f"Error enviando SMS: {str(e)}")
            return None
