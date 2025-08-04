import os
from tkinter import Tk, Button, Label, Entry, filedialog, messagebox
from moviepy.editor import ImageClip, AudioFileClip, concatenate_videoclips
from PIL import Image

# Función para cargar la imagen
def cargar_imagen():
    global imagen_path
    imagen_path = filedialog.askopenfilename(filetypes=[("Image Files", "*.png;*.jpg;*.jpeg")])
    if imagen_path:
        label_imagen.config(text=f"Imagen cargada: {os.path.basename(imagen_path)}")

# Función para cargar el audio
def cargar_audio():
    global audio_path
    audio_path = filedialog.askopenfilename(filetypes=[("Audio Files", "*.mp3;*.wav")])
    if audio_path:
        label_audio.config(text=f"Audio cargada: {os.path.basename(audio_path)}")

# Función para redimensionar la imagen a un tamaño máximo (ej: 1280x720)
def redimensionar_imagen(imagen_path, max_size=(1280, 720)):
    imagen = Image.open(imagen_path)
    # Usar LANCZOS para versiones nuevas de Pillow
    imagen.thumbnail(max_size, Image.Resampling.LANCZOS)
    temp_path = os.path.join(os.path.dirname(imagen_path), "temp_resized_image.jpg")
    imagen.save(temp_path, "JPEG")
    return temp_path

# Función para convertir la imagen en video y mezclarla con el audio
def convertir():
    if not imagen_path or not audio_path:
        messagebox.showerror("Error", "Por favor, carga una imagen y un audio.")
        return

    # Redimensionar la imagen antes de crear el video
    imagen_redimensionada = redimensionar_imagen(imagen_path)

    audio = AudioFileClip(audio_path)

    # Crear un video a partir de la imagen redimensionada con la duración del audio
    video = ImageClip(imagen_redimensionada).set_duration(audio.duration)
    video = video.set_audio(audio)

    # Seleccionar la carpeta de destino
    carpeta_destino = filedialog.askdirectory()
    if not carpeta_destino:
        return

    # Guardar el video usando un códec más rápido
    output_path = os.path.join(carpeta_destino, "output_video.mp4")
    video.write_videofile(output_path, fps=24, codec='mpeg4', audio_codec='aac')

    # Eliminar la imagen temporal redimensionada
    if os.path.exists(imagen_redimensionada):
        os.remove(imagen_redimensionada)

    messagebox.showinfo("Éxito", f"Video creado exitosamente en:\n{output_path}")

# Crear la ventana principal
root = Tk()
root.title("Crear Video desde Imagen y Audio")
root.geometry("600x500")

# Variables globales
imagen_path = None
audio_path = None

# Botón para cargar la imagen
btn_cargar_imagen = Button(root, text="Cargar Imagen", command=cargar_imagen)
btn_cargar_imagen.pack(pady=10)

# Etiqueta para mostrar la imagen cargada
label_imagen = Label(root, text="Imagen no cargada", fg="blue")
label_imagen.pack()

# Botón para cargar el audio
btn_cargar_audio = Button(root, text="Cargar Audio", command=cargar_audio)
btn_cargar_audio.pack(pady=10)

# Etiqueta para mostrar el audio cargado
label_audio = Label(root, text="Audio no cargado", fg="blue")
label_audio.pack()

# Botón para convertir
btn_convertir = Button(root, text="Convertir", command=convertir)
btn_convertir.pack(pady=20)

# Iniciar la aplicación
root.mainloop()