class AdminPanel {
    constructor() {
        this.currentSection = 'home';
        this.contentManager = new ContentManager();
        this.initializeListeners();
        this.loadSection('home');
    }

    async loadSection(sectionName) {
        const contentDiv = document.querySelector('.admin-content');
        try {
            const response = await fetch(`sections/${sectionName}.html`);
            if (response.ok) {
                contentDiv.innerHTML = await response.text();
                this.initializeSectionHandlers(sectionName);
            }
        } catch (error) {
            contentDiv.innerHTML = '<p>Error cargando la sección</p>';
        }
    }

    initializeListeners() {
        document.querySelectorAll('.admin-menu a').forEach(link => {
            link.addEventListener('click', (e) => {
                e.preventDefault();
                const section = e.target.dataset.section;
                this.loadSection(section);
            });
        });
    }

    initializeSectionHandlers(section) {
        switch(section) {
            case 'home':
                this.initializeHomeHandlers();
                break;
            case 'books':
                this.initializeBooksHandlers();
                break;
            case 'images':
                this.initializeImagesHandlers();
                break;
        }
    }

    // Manejadores específicos para cada sección
    initializeHomeHandlers() {
        // Implementar manejadores para la página principal
    }

    initializeBooksHandlers() {
        // Implementar manejadores para la sección de libros
    }

    initializeImagesHandlers() {
        // Implementar manejadores para la sección de imágenes
    }
}

// Inicializar el panel cuando el DOM esté listo
document.addEventListener('DOMContentLoaded', () => {
    const panel = new AdminPanel();
});
