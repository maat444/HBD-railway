class BooksManager {
    constructor() {
        this.booksList = document.getElementById('booksList');
        this.bookForm = document.getElementById('bookForm');
        this.currentBookId = null;
        this.initializeListeners();
        this.loadBooks();
    }

    initializeListeners() {
        document.getElementById('newBookForm').addEventListener('submit', (e) => {
            e.preventDefault();
            this.saveBook();
        });

        document.getElementById('bookCover').addEventListener('change', (e) => {
            this.handleCoverUpload(e.target.files[0]);
        });
    }

    async loadBooks() {
        try {
            const response = await fetch('/admin/api/books');
            const data = await response.json();
            if (data.success) {
                this.renderBooks(data.books);
            }
        } catch (error) {
            showNotification('Error cargando libros', 'error');
        }
    }

    renderBooks(books) {
        this.booksList.innerHTML = books.map(book => `
            <div class="book-card" data-id="${book.id}">
                <img src="${book.cover}" alt="${book.title}">
                <h3>${book.title}</h3>
                <div class="book-actions">
                    <button onclick="booksManager.editBook(${book.id})">Editar</button>
                    <button onclick="booksManager.deleteBook(${book.id})">Eliminar</button>
                </div>
            </div>
        `).join('');
    }

    async saveBook() {
        const formData = new FormData(document.getElementById('newBookForm'));
        try {
            const response = await fetch('/admin/api/books', {
                method: this.currentBookId ? 'PUT' : 'POST',
                body: formData
            });
            const data = await response.json();
            if (data.success) {
                showNotification('Libro guardado correctamente', 'success');
                this.loadBooks();
                this.hideBookForm();
            }
        } catch (error) {
            showNotification('Error guardando libro', 'error');
        }
    }

    showAddBookForm() {
        this.currentBookId = null;
        document.getElementById('newBookForm').reset();
        this.bookForm.style.display = 'block';
    }

    hideBookForm() {
        this.bookForm.style.display = 'none';
    }
}
