class AdminPanel {
    constructor() {
        this.initializeListeners();
    }

    async savePage(pageName, content) {
        try {
            const response = await fetch('/admin/save/page', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ page_name: pageName, content: content })
            });
            const data = await response.json();
            if (data.success) {
                this.showNotification('Contenido guardado correctamente', 'success');
            } else {
                throw new Error(data.error);
            }
        } catch (error) {
            this.showNotification('Error al guardar: ' + error.message, 'error');
        }
    }

    async uploadImage(file, section) {
        const formData = new FormData();
        formData.append('image', file);
        formData.append('section', section);

        try {
            const response = await fetch('/admin/save/image', {
                method: 'POST',
                body: formData
            });
            const data = await response.json();
            if (data.success) {
                this.showNotification('Imagen subida correctamente', 'success');
                return data.path;
            } else {
                throw new Error(data.error);
            }
        } catch (error) {
            this.showNotification('Error al subir imagen: ' + error.message, 'error');
            return null;
        }
    }

    showNotification(message, type = 'info') {
        const notification = document.createElement('div');
        notification.className = `notification ${type}`;
        notification.textContent = message;
        document.body.appendChild(notification);
        setTimeout(() => notification.remove(), 3000);
    }

    initializeListeners() {
        // Form submissions
        document.querySelectorAll('form[data-admin-form]').forEach(form => {
            form.addEventListener('submit', async (e) => {
                e.preventDefault();
                const pageName = form.dataset.page;
                const formData = new FormData(form);
                const content = Object.fromEntries(formData.entries());
                await this.savePage(pageName, content);
            });
        });

        // Image uploads
        document.querySelectorAll('input[type="file"][data-section]').forEach(input => {
            input.addEventListener('change', async (e) => {
                const files = e.target.files;
                const section = input.dataset.section;
                for (let file of files) {
                    await this.uploadImage(file, section);
                }
            });
        });
    }
}

// Inicializar panel de administración
const admin = new AdminPanel();
