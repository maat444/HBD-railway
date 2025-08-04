from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename
import os
import json

app = Flask(__name__)

class SimpleCMS:
    def __init__(self, content_dir):
        # Crear directorio para contenido si no existe
        self.content_dir = content_dir
        os.makedirs(content_dir, exist_ok=True)
    
    def save_page(self, page_name, content):
        """
        Guarda el contenido de una página
        Ejemplo: save_page('home', {'title': 'Inicio', 'content': 'Bienvenido'})
        """
        file_path = os.path.join(self.content_dir, f"{page_name}.json")
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(content, f, ensure_ascii=False, indent=2)
    
    def get_page(self, page_name):
        """
        Recupera el contenido de una página
        Ejemplo: get_page('home') -> {'title': 'Inicio', 'content': 'Bienvenido'}
        """
        file_path = os.path.join(self.content_dir, f"{page_name}.json")
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return None

    def list_pages(self):
        """
        Lista todas las páginas disponibles
        """
        pages = []
        for file in os.listdir(self.content_dir):
            if file.endswith('.json'):
                pages.append(file[:-5])  # Remove .json extension
        return pages

    def delete_page(self, page_name):
        """
        Elimina una página
        """
        file_path = os.path.join(self.content_dir, f"{page_name}.json")
        if os.path.exists(file_path):
            os.remove(file_path)
            return True
        return False

# Rutas de la API para el CMS
@app.route('/admin/save/<page>', methods=['POST'])
def save_page(page):
    """
    API endpoint para guardar contenido de página
    """
    try:
        cms = SimpleCMS('content')
        cms.save_page(page, request.json)
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
