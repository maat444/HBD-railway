class ContentManager {
    constructor() {
        this.config = CONFIG;
    }

    // Gestión de contenido principal
    saveHeroContent(data) {
        localStorage.setItem(this.config.storagePrefix + 'hero', JSON.stringify(data));
        this.updateHeroSection(data);
    }

    // Gestión de libros
    saveBook(bookData) {
        let books = this.getBooks();
        books.push(bookData);
        localStorage.setItem(this.config.storagePrefix + 'books', JSON.stringify(books));
        this.updateBooksGrid(books);
    }

    // Gestión de imágenes
    saveImage(imageFile) {
        return new Promise((resolve, reject) => {
            const reader = new FileReader();
            reader.onload = (e) => {
                let images = this.getImages();
                images.push({
                    id: Date.now(),
                    src: e.target.result,
                    name: imageFile.name
                });
                localStorage.setItem(this.config.storagePrefix + 'images', JSON.stringify(images));
                resolve(images);
            };
            reader.onerror = reject;
            reader.readAsDataURL(imageFile);
        });
    }

    // Actualizadores de UI
    updateHeroSection(data) {
        const hero = document.querySelector('.hero');
        if (hero) {
            hero.querySelector('h1').textContent = data.title;
            hero.querySelector('h4').textContent = data.subtitle;
            hero.querySelector('p').textContent = data.description;
        }
    }

    updateBooksGrid(books) {
        const grid = document.querySelector('.book-grid');
        if (grid) {
            grid.innerHTML = books.map(book => `
                <div class="book-card">
                    <img src="${book.cover || this.config.defaultImagePath}" alt="${book.title}">
                    <h3>${book.title}</h3>
                    <p>${book.description}</p>
                </div>
            `).join('');
        }
    }

    // Getters
    getHeroContent() {
        return JSON.parse(localStorage.getItem(this.config.storagePrefix + 'hero')) || this.config.sections.hero;
    }

    getBooks() {
        return JSON.parse(localStorage.getItem(this.config.storagePrefix + 'books')) || [];
    }

    getImages() {
        return JSON.parse(localStorage.getItem(this.config.storagePrefix + 'images')) || [];
    }
}
