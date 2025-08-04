from flask import Flask, render_template, request, send_file, jsonify, session
from werkzeug.utils import secure_filename
import os
from moviepy.editor import ImageClip, AudioFileClip
import uuid
import threading
import time
from collections import defaultdict
from datetime import datetime, timedelta
import mimetypes

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max-limit
app.config['SECRET_KEY'] = os.urandom(24)  # Para sesiones seguras
ALLOWED_IMAGE_EXTENSIONS = {'png', 'jpg', 'jpeg'}
ALLOWED_AUDIO_EXTENSIONS = {'mp3', 'wav', 'aac'}

# Diccionario con bloqueo para concurrencia
progress_dict = defaultdict(lambda: 0)
progress_lock = threading.Lock()

# Asegurar que existe el directorio de uploads
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Limpiar archivos antiguos cada hora
def cleanup_old_files():
    while True:
        now = datetime.now()
        for filename in os.listdir(app.config['UPLOAD_FOLDER']):
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            if os.path.isfile(file_path):
                file_mtime = datetime.fromtimestamp(os.path.getmtime(file_path))
                if now - file_mtime > timedelta(hours=1):
                    try:
                        os.remove(file_path)
                    except OSError:
                        pass
        time.sleep(3600)  # Ejecutar cada hora

threading.Thread(target=cleanup_old_files, daemon=True).start()

def allowed_file(filename, allowed_extensions):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_extensions

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload():
    if 'imagen' not in request.files or 'audio' not in request.files:
        return jsonify({'error': 'Faltan archivos'}), 400

    imagen = request.files['imagen']
    audio = request.files['audio']

    if not allowed_file(imagen.filename, ALLOWED_IMAGE_EXTENSIONS):
        return jsonify({'error': 'Formato de imagen no permitido'}), 400
    if not allowed_file(audio.filename, ALLOWED_AUDIO_EXTENSIONS):
        return jsonify({'error': 'Formato de audio no permitido'}), 400

    imagen_filename = secure_filename(f"{uuid.uuid4()}_{imagen.filename}")
    audio_filename = secure_filename(f"{uuid.uuid4()}_{audio.filename}")
    imagen_path = os.path.join(app.config['UPLOAD_FOLDER'], imagen_filename)
    audio_path = os.path.join(app.config['UPLOAD_FOLDER'], audio_filename)

    imagen.save(imagen_path)
    audio.save(audio_path)

    task_id = str(uuid.uuid4())
    session['tasks'] = session.get('tasks', []) + [task_id]  # Asociar tarea a la sesión
    with progress_lock:
        progress_dict[task_id] = 0

    def process_video():
        audio_clip = None
        video_clip = None
        try:
            if not os.path.isfile(imagen_path) or not os.path.isfile(audio_path):
                with progress_lock:
                    progress_dict[task_id] = {'error': 'Archivos no encontrados'}
                return

            with AudioFileClip(audio_path) as audio_clip:
                with ImageClip(imagen_path).set_duration(audio_clip.duration) as video_clip:
                    video = video_clip.set_audio(audio_clip)
                    output_filename = f"video_{uuid.uuid4()}.mp4"
                    output_path = os.path.join(app.config['UPLOAD_FOLDER'], output_filename)

                    class ProgressLogger:
                        def __init__(self, task_id):
                            self.task_id = task_id
                        def __call__(self, **kwargs):
                            percent = kwargs.get('percent', 0)
                            with progress_lock:
                                progress_dict[self.task_id] = int(percent) if isinstance(percent, (int, float)) else 0
                        def message(self, s):
                            pass
                        def error(self, s):
                            pass
                        def iter_bar(self, *args, **kwargs):
                            while True:
                                yield

                    logger = ProgressLogger(task_id)

                    video.write_videofile(
                        output_path,
                        fps=24,
                        codec='libx264',
                        audio_codec='aac',
                        logger=logger,
                        verbose=False,
                        threads=4  # Aumentar hilos para mejor rendimiento
                    )

                    with progress_lock:
                        progress_dict[task_id] = 100

                    if os.path.isfile(output_path) and os.path.getsize(output_path) > 0:
                        with progress_lock:
                            progress_dict[task_id] = {'done': True, 'video_url': f'/download/{output_filename}'}
                    else:
                        with progress_lock:
                            progress_dict[task_id] = {'error': 'El video no se generó correctamente'}
                            if os.path.exists(output_path):
                                os.remove(output_path)

        except Exception as e:
            with progress_lock:
                progress_dict[task_id] = {'error': f'Error: {str(e)}'}
        finally:
            if os.path.exists(imagen_path):
                os.remove(imagen_path)
            if os.path.exists(audio_path):
                os.remove(audio_path)

    threading.Thread(target=process_video, daemon=True).start()
    return jsonify({'task_id': task_id})

@app.route('/progress/<task_id>')
def progress(task_id):
    if task_id not in session.get('tasks', []):
        return jsonify({'error': 'Tarea no autorizada'}), 403
    with progress_lock:
        prog = progress_dict.get(task_id, 0)
        if isinstance(prog, dict) and ('done' in prog or 'error' in prog):
            del progress_dict[task_id]  # Limpiar después de completar o fallar
        return jsonify({'progress': prog})

@app.route('/download/<filename>')
def download(filename):
    filename = secure_filename(filename)
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    if not os.path.isfile(file_path):
        return jsonify({'error': 'Archivo no encontrado'}), 404
    return send_file(file_path, as_attachment=True)

if __name__ == '__main__':
    app.run(debug=False, host='0.0.0.0', port=5000)  # Ajustar para producción