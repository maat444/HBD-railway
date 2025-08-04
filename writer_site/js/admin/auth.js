class AuthManager {
    constructor() {
        this.isAuthenticated = false;
        this.checkAuth();
    }

    checkAuth() {
        this.isAuthenticated = localStorage.getItem('adminToken') !== null;
        if (!this.isAuthenticated && !window.location.href.includes('login.html')) {
            window.location.href = 'login.html';
        }
    }

    login(username, password) {
        // Por ahora, autenticación simple
        if (username === 'admin' && password === 'admin123') {
            localStorage.setItem('adminToken', 'logged_in');
            window.location.href = 'panel.html';
            return true;
        }
        return false;
    }

    logout() {
        localStorage.removeItem('adminToken');
        window.location.href = 'login.html';
    }
}

const auth = new AuthManager();

document.getElementById('adminLoginForm')?.addEventListener('submit', function(e) {
    e.preventDefault();
    const username = this.username.value;
    const password = this.password.value;
    
    if (auth.login(username, password)) {
        showNotification('Inicio de sesión exitoso', 'success');
    } else {
        showNotification('Credenciales incorrectas', 'error');
    }
});
