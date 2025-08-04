// JavaScript principal

// Navegación responsive
document.addEventListener('DOMContentLoaded', function() {
    const header = document.querySelector('header');
    
    window.addEventListener('scroll', () => {
        if (window.scrollY > 100) {
            header.classList.add('scrolled');
        } else {
            header.classList.remove('scrolled');
        }
    });
});

// Botón de volver arriba
const scrollButton = document.createElement('button');
scrollButton.innerHTML = '↑';
scrollButton.className = 'scroll-top';
document.body.appendChild(scrollButton);

scrollButton.addEventListener('click', () => {
    window.scrollTo({
        top: 0,
        behavior: 'smooth'
    });
});

// Mostrar/ocultar botón según el scroll
window.addEventListener('scroll', () => {
    if (window.scrollY > 300) {
        scrollButton.style.display = 'block';
    } else {
        scrollButton.style.display = 'none';
    }
});

// Botón de inicio
const homeButton = document.createElement('a');
homeButton.innerHTML = '🏠 <span>Inicio</span>';
homeButton.className = 'home-button';
homeButton.href = '/index.html';
document.body.appendChild(homeButton);

// Ocultar botón de inicio en la página principal
if (window.location.pathname.endsWith('index.html')) {
    homeButton.style.display = 'none';
}