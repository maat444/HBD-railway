class AdminNavigation {
    constructor() {
        this.sidebar = document.querySelector('.admin-sidebar');
        this.mainContent = document.querySelector('.admin-main');
        this.navLinks = document.querySelectorAll('.admin-nav a');
        this.isSmallScreen = window.innerWidth <= 768;
        this.sidebarVisible = true;

        this.init();
    }

    init() {
        // Añadir botón toggle para móviles
        this.createToggleButton();
        
        // Manejar eventos de navegación
        this.handleNavigation();
        
        // Manejar cambios de tamaño de ventana
        this.handleResize();

        // Manejar superposición del sidebar
        this.handleSidebarOverlay();
    }

    createToggleButton() {
        const toggleBtn = document.createElement('button');
        toggleBtn.className = 'sidebar-toggle';
        toggleBtn.innerHTML = '<i class="fas fa-bars"></i>';
        document.querySelector('.admin-brand').prepend(toggleBtn);

        toggleBtn.addEventListener('click', () => this.toggleSidebar());
    }

    toggleSidebar() {
        this.sidebarVisible = !this.sidebarVisible;
        this.sidebar.classList.toggle('collapsed');
        this.mainContent.classList.toggle('expanded');
        
        if (this.isSmallScreen) {
            this.sidebar.style.transform = this.sidebarVisible ? 'translateX(0)' : 'translateX(-100%)';
        }
    }

    handleNavigation() {
        this.navLinks.forEach(link => {
            link.addEventListener('click', (e) => {
                // Si hay un formulario con cambios sin guardar
                if (this.hasUnsavedChanges()) {
                    if (!confirm('Hay cambios sin guardar. ¿Deseas continuar?')) {
                        e.preventDefault();
                        return;
                    }
                }

                // En móviles, ocultar sidebar después de hacer clic
                if (this.isSmallScreen) {
                    this.toggleSidebar();
                }

                // Actualizar estado activo
                this.navLinks.forEach(l => l.classList.remove('active'));
                link.classList.add('active');
            });
        });
    }

    handleResize() {
        window.addEventListener('resize', () => {
            this.isSmallScreen = window.innerWidth <= 768;
            this.adjustLayout();
        });
    }

    handleSidebarOverlay() {
        // Crear overlay para móviles
        const overlay = document.createElement('div');
        overlay.className = 'sidebar-overlay';
        document.body.appendChild(overlay);

        // Click en overlay cierra sidebar
        overlay.addEventListener('click', () => {
            if (this.sidebarVisible && this.isSmallScreen) {
                this.toggleSidebar();
            }
        });

        // Manejar foco en formularios
        const formInputs = document.querySelectorAll('input, textarea, select');
        formInputs.forEach(input => {
            input.addEventListener('focus', () => {
                if (this.isSmallScreen && this.sidebarVisible) {
                    this.toggleSidebar();
                }
            });
        });
    }

    adjustLayout() {
        if (this.isSmallScreen) {
            this.sidebar.style.position = 'fixed';
            this.mainContent.style.marginLeft = '0';
        } else {
            this.sidebar.style.position = 'fixed';
            this.sidebar.style.transform = 'translateX(0)';
            this.mainContent.style.marginLeft = this.sidebarVisible ? '250px' : '0';
        }
    }

    hasUnsavedChanges() {
        const form = document.querySelector('form.post-form');
        if (!form) return false;

        const formData = new FormData(form);
        return Array.from(formData.entries()).some(([key, value]) => value !== '');
    }
}

// Inicializar cuando el DOM esté listo
document.addEventListener('DOMContentLoaded', () => {
    const adminNav = new AdminNavigation();
});
