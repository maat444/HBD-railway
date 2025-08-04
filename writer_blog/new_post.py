import os
from datetime import datetime
import sys

def create_new_post(title):
    # Crear slug desde el título
    slug = title.lower().replace(' ', '-')
    # Eliminar caracteres no alfanuméricos
    slug = ''.join(c for c in slug if c.isalnum() or c == '-')
    
    # Crear el contenido del post
    content = f"""---
title: {title}
date: {datetime.now().strftime('%Y-%m-%d')}
summary: Escribe aquí un resumen del post
---

# {title}

Escribe aquí el contenido de tu post...
"""
    
    # Asegurar que existe el directorio posts
    posts_dir = 'posts'
    if not os.path.exists(posts_dir):
        os.makedirs(posts_dir)
    
    # Guardar el archivo
    file_path = os.path.join(posts_dir, f'{slug}.md')
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f'Post creado en: {file_path}')
    return file_path

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Uso: python new_post.py 'Título del Post'")
        sys.exit(1)
    
    title = sys.argv[1]
    file_path = create_new_post(title)
    print(f"Puedes editar tu post en: {file_path}")
