from flask import Flask, request, jsonify, render_template
from werkzeug.utils import secure_filename
import os
from .database import SiteDatabase

app = Flask(__name__)
db = SiteDatabase()

UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), '..', 'images')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/admin/save/page', methods=['POST'])
def save_page():
    data = request.json
    try:
        db.save_page_content(data['page_name'], data['content'])
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/admin/save/book', methods=['POST'])
def save_book():
    if 'cover' not in request.files:
        return jsonify({'success': False, 'error': 'No cover image'}), 400
    
    file = request.files['cover']
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], 'books', filename))
        
        book_data = {
            'title': request.form['title'],
            'description': request.form['description'],
            'cover_image': f'images/books/{filename}',
            'price': float(request.form.get('price', 0)),
            'publish_date': request.form.get('publish_date')
        }
        
        db.save_book(book_data)
        return jsonify({'success': True})
    
    return jsonify({'success': False, 'error': 'Invalid file'}), 400

@app.route('/admin/save/image', methods=['POST'])
def save_image():
    if 'image' not in request.files:
        return jsonify({'success': False, 'error': 'No image file'}), 400
    
    file = request.files['image']
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        section = request.form.get('section', 'general')
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], section, filename))
        
        db.save_image(filename, f'images/{section}/{filename}', section)
        return jsonify({'success': True})
    
    return jsonify({'success': False, 'error': 'Invalid file'}), 400
