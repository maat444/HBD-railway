document.addEventListener('DOMContentLoaded', function() {
    // Navegación entre secciones
    const menuLinks = document.querySelectorAll('.admin-menu a');
    const sections = document.querySelectorAll('.admin-section');

    menuLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            const targetSection = this.dataset.section;
            
            // Ocultar todas las secciones
            sections.forEach(section => {
                section.classList.remove('active');
            });
            
            // Mostrar sección seleccionada
            document.getElementById(targetSection).classList.add('active');
        });
    });

    // Manejo de formularios
    const heroForm = document.getElementById('heroForm');
    heroForm.addEventListener('submit', function(e) {
        e.preventDefault();
        const formData = new FormData(this);
        
        // Guardar en localStorage (como ejemplo)
        const data = {};
        formData.forEach((value, key) => {
            data[key] = value;
        });
        localStorage.setItem('heroContent', JSON.stringify(data));
        
        alert('Cambios guardados');
    });

    // Manejo de imágenes
    const imageInput = document.getElementById('imageInput');
    const imageGrid = document.querySelector('.image-grid');

    imageInput.addEventListener('change', function(e) {
        const files = e.target.files;
        
        for(let file of files) {
            const reader = new FileReader();
            reader.onload = function(e) {
                const img = document.createElement('img');
                img.src = e.target.result;
                img.className = 'uploaded-image';
                imageGrid.appendChild(img);
            }
            reader.readAsDataURL(file);
        }
    });
});
