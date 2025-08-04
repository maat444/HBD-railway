class LoginManager {
    constructor() {
        this.credentialsForm = document.getElementById('credentialsForm');
        this.smsForm = document.getElementById('smsVerificationForm');
        this.countdown = document.getElementById('countdown');
        this.initializeListeners();
    }

    initializeListeners() {
        this.credentialsForm.addEventListener('submit', (e) => {
            e.preventDefault();
            this.handleCredentials();
        });

        this.smsForm.addEventListener('submit', (e) => {
            e.preventDefault();
            this.verifyCode();
        });

        document.getElementById('resendCode').addEventListener('click', () => {
            this.resendVerificationCode();
        });
    }

    async handleCredentials() {
        const formData = new FormData(this.credentialsForm);
        try {
            const response = await fetch('/admin/auth/login', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();
            if (data.success) {
                this.credentialsForm.style.display = 'none';
                this.smsForm.style.display = 'block';
                this.startCountdown();
            } else {
                showNotification('Credenciales incorrectas', 'error');
            }
        } catch (error) {
            showNotification('Error en el servidor', 'error');
        }
    }

    async verifyCode() {
        const code = document.getElementById('smsCode').value;
        try {
            const response = await fetch('/admin/auth/verify', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ code })
            });

            const data = await response.json();
            if (data.success) {
                window.location.href = '/admin/panel';
            } else {
                showNotification('Código incorrecto', 'error');
            }
        } catch (error) {
            showNotification('Error en la verificación', 'error');
        }
    }

    startCountdown() {
        let timeLeft = 180; // 3 minutos
        const timer = setInterval(() => {
            const minutes = Math.floor(timeLeft / 60);
            const seconds = timeLeft % 60;
            this.countdown.textContent = 
                `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
            
            if (timeLeft <= 0) {
                clearInterval(timer);
                this.countdown.textContent = 'Expirado';
            }
            timeLeft--;
        }, 1000);
    }

    async resendVerificationCode() {
        try {
            const response = await fetch('/admin/auth/resend-code', {
                method: 'POST'
            });
            const data = await response.json();
            if (data.success) {
                showNotification('Código reenviado', 'success');
                this.startCountdown();
            }
        } catch (error) {
            showNotification('Error al reenviar código', 'error');
        }
    }
}

const loginManager = new LoginManager();
