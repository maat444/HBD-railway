// Funciones para el panel de administración
document.addEventListener('DOMContentLoaded', function() {
    // Confirmación para eliminar posts
    const deleteButtons = document.querySelectorAll('.delete-btn');
    deleteButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            const postId = this.dataset.postId;
            
            if (confirm('¿Estás seguro de que deseas eliminar este post?')) {
                deletePost(postId);
            }
        });
    });

    // Previsualización de posts
    const previewButtons = document.querySelectorAll('.preview-btn');
    previewButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            const postId = this.dataset.postId;
            previewPost(postId);
        });
    });

    // Editor de texto enriquecido
    const contentEditor = document.getElementById('content');
    if (contentEditor) {
        initTextEditor(contentEditor);
    }

    // Manejo de subida de imágenes
    const imageUpload = document.getElementById('image-upload');
    if (imageUpload) {
        imageUpload.addEventListener('change', handleImageUpload);
    }

    // Gestión de tags
    const tagInput = document.getElementById('tags');
    if (tagInput) {
        initTagManager(tagInput);
    }
});

// Función para eliminar posts
async function deletePost(postId) {
    try {
        const response = await fetch(`/admin/post/${postId}/delete`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        });

        if (response.ok) {
            const result = await response.json();
            if (result.success) {
                document.querySelector(`#post-${postId}`).remove();
                showNotification('Post eliminado correctamente', 'success');
            }
        } else {
            throw new Error('Error al eliminar el post');
        }
    } catch (error) {
        showNotification('Error al eliminar el post', 'error');
        console.error('Error:', error);
    }
}

// Función para previsualizar posts
function previewPost(postId) {
    const previewWindow = window.open('', '_blank');
    const content = document.querySelector(`#post-content-${postId}`).value;
    const title = document.querySelector(`#post-title-${postId}`).value;

    previewWindow.document.write(`
        <html>
            <head>
                <title>Preview: ${title}</title>
                <link rel="stylesheet" href="/static/css/blog.css">
            </head>
            <body>
                <div class="preview-container">
                    <h1>${title}</h1>
                    <div class="content">${content}</div>
                </div>
            </body>
        </html>
    `);
}

// Función para mostrar notificaciones
function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.textContent = message;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.remove();
    }, 3000);
}

// Función para inicializar el editor de texto
function initTextEditor(element) {
    // Aquí puedes integrar un editor de texto enriquecido
    // como TinyMCE, CKEditor, etc.
}

// Función para manejar la subida de imágenes
async function handleImageUpload(event) {
    const file = event.target.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append('image', file);

    try {
        const response = await fetch('/admin/upload-image', {
            method: 'POST',
            body: formData
        });

        if (response.ok) {
            const data = await response.json();
            insertImageUrl(data.url);
        }
    } catch (error) {
        showNotification('Error al subir la imagen', 'error');
    }
}

// Función para gestionar tags
function initTagManager(element) {
    let tags = new Set();

    element.addEventListener('keydown', function(e) {
        if (e.key === 'Enter' || e.key === ',') {
            e.preventDefault();
            const tag = this.value.trim();
            if (tag && !tags.has(tag)) {
                tags.add(tag);
                updateTagsDisplay();
            }
            this.value = '';
        }
    });

    function updateTagsDisplay() {
        const container = document.getElementById('tags-container');
        container.innerHTML = '';
        tags.forEach(tag => {
            const span = document.createElement('span');
            span.className = 'tag';
            span.textContent = tag;
            container.appendChild(span);
        });
    }
}
