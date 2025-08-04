document.addEventListener('DOMContentLoaded', function() {
    const contentManager = new ContentManager();

    // Cargar contenido existente
    const heroContent = contentManager.getHeroContent();
    document.getElementById('heroTitle').value = heroContent.title;
    document.getElementById('heroSubtitle').value = heroContent.subtitle;
    document.getElementById('heroDescription').value = heroContent.description;

    // Manejadores de formularios
    document.getElementById('heroForm').addEventListener('submit', function(e) {
        e.preventDefault();
        const data = {
            title: this.querySelector('[name="heroTitle"]').value,
            subtitle: this.querySelector('[name="heroSubtitle"]').value,
            description: this.querySelector('[name="heroDescription"]').value
        };
        contentManager.saveHeroContent(data);
        showNotification('Contenido principal actualizado');
    });

    // Manejador de imágenes
    document.getElementById('imageInput').addEventListener('change', async function(e) {
        const files = Array.from(e.target.files);
        for (let file of files) {
            try {
                await contentManager.saveImage(file);
                showNotification(`Imagen ${file.name} guardada`);
            } catch (error) {
                showNotification(`Error al guardar ${file.name}`, 'error');
            }
        }
        updateImageGrid();
    });

    // Funciones auxiliares
    function showNotification(message, type = 'success') {
        const notification = document.createElement('div');
        notification.className = `notification ${type}`;
        notification.textContent = message;
        document.body.appendChild(notification);
        setTimeout(() => notification.remove(), 3000);
    }

    function updateImageGrid() {
        const images = contentManager.getImages();
        const grid = document.querySelector('.image-grid');
        grid.innerHTML = images.map(img => `
            <div class="image-item">
                <img src="${img.src}" alt="${img.name}">
                <button onclick="deleteImage(${img.id})">Eliminar</button>
            </div>
        `).join('');
    }
});
