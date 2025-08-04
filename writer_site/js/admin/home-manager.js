class HomeManager {
    constructor() {
        this.form = document.getElementById('heroForm');
        this.imagePreview = document.getElementById('currentHeroImage');
        this.initializeListeners();
        this.loadCurrentContent();
    }

    initializeListeners() {
        this.form.addEventListener('submit', (e) => {
            e.preventDefault();
            this.saveContent();
        });

        document.getElementById('heroImage').addEventListener('change', (e) => {
            this.handleImageUpload(e.target.files[0]);
        });
    }

    async loadCurrentContent() {
        try {
            const response = await fetch('/admin/api/content/home');
            const data = await response.json();
            if (data.success) {
                this.form.title.value = data.content.title;
                this.form.subtitle.value = data.content.subtitle;
                this.form.description.value = data.content.description;
                if (data.content.background_image) {
                    this.imagePreview.innerHTML = `<img src="${data.content.background_image}">`;
                }
            }
        } catch (error) {
            showNotification('Error cargando contenido', 'error');
        }
    }

    async saveContent() {
        const formData = new FormData(this.form);
        try {
            const response = await fetch('/admin/api/content/home', {
                method: 'POST',
                body: formData
            });
            const data = await response.json();
            if (data.success) {
                showNotification('Contenido guardado correctamente', 'success');
            } else {
                throw new Error(data.error);
            }
        } catch (error) {
            showNotification('Error guardando contenido', 'error');
        }
    }

    async handleImageUpload(file) {
        if (!file) return;
        const reader = new FileReader();
        reader.onload = (e) => {
            this.imagePreview.innerHTML = `<img src="${e.target.result}">`;
        };
        reader.readAsDataURL(file);
    }
}
