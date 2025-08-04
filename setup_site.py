import os
import shutil

def create_directory_structure():
    # Estructura base del proyecto
    base_path = os.path.dirname(os.path.abspath(__file__))
    
    # Estructura para el sitio web estático
    static_dirs = [
        'writer_site',
        'writer_site/css',
        'writer_site/js',
        'writer_site/images',
        'writer_site/blog'
    ]
    
    # Estructura para el sistema del blog
    blog_dirs = [
        'writer_blog',
        'writer_blog/static/css',
        'writer_blog/static/js',
        'writer_blog/static/uploads',
        'writer_blog/templates/admin',
        'writer_blog/templates/blog',
        'writer_blog/instance'
    ]
    
    # Crear directorios
    for dir_path in static_dirs + blog_dirs:
        full_path = os.path.join(base_path, dir_path)
        os.makedirs(full_path, exist_ok=True)
        print(f'Creado directorio: {full_path}')

def create_empty_files():
    files = {
        # Sitio web estático
        'writer_site/index.html': '<!-- Página principal -->',
        'writer_site/about.html': '<!-- Página Sobre Mí -->',
        'writer_site/books.html': '<!-- Página de Libros -->',
        'writer_site/contact.html': '<!-- Página de Contacto -->',
        'writer_site/css/style.css': '/* Estilos principales */',
        'writer_site/js/main.js': '// JavaScript principal',
        
        # Sistema del blog
        'writer_blog/app.py': '# Aplicación Flask',
        'writer_blog/config.py': '# Configuración',
        'writer_blog/requirements.txt': 'flask\nflask-sqlalchemy\nflask-login',
    }
    
    base_path = os.path.dirname(os.path.abspath(__file__))
    
    for file_path, content in files.items():
        full_path = os.path.join(base_path, file_path)
        with open(full_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f'Creado archivo: {full_path}')

def copy_existing_files():
    # Aquí copiaremos los archivos existentes a sus nuevas ubicaciones
    files_to_copy = {
        'css/style.css': 'writer_site/css/style.css',
        'js/main.js': 'writer_site/js/main.js',
        # Añade aquí más archivos según sea necesario
    }
    
    base_path = os.path.dirname(os.path.abspath(__file__))
    
    for source, dest in files_to_copy.items():
        source_path = os.path.join(base_path, source)
        dest_path = os.path.join(base_path, dest)
        if os.path.exists(source_path):
            shutil.copy2(source_path, dest_path)
            print(f'Copiado: {source} -> {dest}')

if __name__ == '__main__':
    print("Iniciando configuración del sitio web...")
    create_directory_structure()
    create_empty_files()
    copy_existing_files()
    print("\nConfiguración completada!")
    print("\nPasos siguientes:")
    print("1. Instalar dependencias: pip install -r writer_blog/requirements.txt")
    print("2. Configurar la base de datos: python writer_blog/app.py")
    print("3. Iniciar el servidor de desarrollo: python writer_blog/app.py")
