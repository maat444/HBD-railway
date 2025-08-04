class ImagesManager {
    constructor() {
        this.gallery = document.getElementById('imageGallery');
        this.uploadForm = document.getElementById('imageUploadForm');
        this.previewGrid = document.getElementById('uploadPreview');
        this.currentFilter = 'all';
        this.initializeListeners();
        this.loadImages();
    }

    initializeListeners() {
        this.uploadForm.addEventListener('submit', (e) => {
            e.preventDefault();
            this.uploadImages();
        });

        document.getElementById('imageFiles').addEventListener('change', (e) => {
            this.showUploadPreviews(e.target.files);
        });

        document.querySelectorAll('.filter-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                this.filterImages(e.target.dataset.section);
            });
        });
    }

    async loadImages() {
        try {
            const response = await fetch('/admin/api/images');
            const data = await response.json();
            if (data.success) {
                this.renderGallery(data.images);
            }
        } catch (error) {
            showNotification('Error cargando imágenes', 'error');
        }
    }

    renderGallery(images) {
        this.gallery.innerHTML = images
            .filter(img => this.currentFilter === 'all' || img.section === this.currentFilter)
            .map(img => `
                <div class="image-item" data-section="${img.section}">
                    <img src="${img.path}" alt="${img.filename}">
                    <div class="image-actions">
                        <button onclick="imagesManager.deleteImage(${img.id})">Eliminar</button>
                    </div>
                </div>
            `).join('');
    }

    async uploadImages() {
        const formData = new FormData(this.uploadForm);
        try {
            const response = await fetch('/admin/api/images', {
                method: 'POST',
                body: formData
            });
            const data = await response.json();
            if (data.success) {
                showNotification('Imágenes subidas correctamente', 'success');
                this.loadImages();
                this.uploadForm.reset();
                this.previewGrid.innerHTML = '';
            }
        } catch (error) {
            showNotification('Error subiendo imágenes', 'error');
        }
    }

    filterImages(section) {
        this.currentFilter = section;
        document.querySelectorAll('.filter-btn').forEach(btn => {
            btn.classList.toggle('active', btn.dataset.section === section);
        });
        this.loadImages();
    }
}
