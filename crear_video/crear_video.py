import os
from tkinter import Tk, Button, Label, Entry, filedialog, messagebox
from moviepy.editor import ImageClip, AudioFileClip, VideoClip, concatenate_videoclips
from PIL import Image, ImageEnhance, ImageFilter
import numpy as np
import random

# Permitir cargar varias imágenes
def cargar_imagen():
    global imagenes_path
    imagenes_path = filedialog.askopenfilenames(filetypes=[("Image Files", "*.png;*.jpg;*.jpeg")])
    if imagenes_path:
        label_imagen.config(text=f"{len(imagenes_path)} imágenes cargadas")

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
    if not imagenes_path or not audio_path:
        messagebox.showerror("Error", "Por favor, carga una o más imágenes y un audio.")
        return

    audio = AudioFileClip(audio_path)
    duration = audio.duration
    cycle_duration = 20.0  # duración de cada ciclo de degradación
    static_duration = 5.0  # duración del clip estático en segundos

    # Calcular la cantidad de ciclos completos que caben en el audio
    total_cycle = int(duration // (cycle_duration + static_duration))
    remainder = duration - total_cycle * (cycle_duration + static_duration)

    clips = []
    temp_files = []

    efectos = ["color", "brillo", "saturacion", "desenfoque", "rotacion", "zoom"]

    for i in range(total_cycle):
        # Seleccionar aleatoriamente una imagen para este ciclo
        imagen_path = random.choice(imagenes_path)
        imagen_redimensionada = redimensionar_imagen(imagen_path)
        temp_files.append(imagen_redimensionada)
        img = Image.open(imagen_redimensionada).convert("RGB")
        img_np = np.array(img).astype(np.float32)

        # Clip estático de alta resolución
        static_clip = ImageClip(imagen_redimensionada).set_duration(static_duration)
        clips.append(static_clip)

        # Generar color aleatorio para este ciclo
        random_color = np.random.randint(0, 256, size=(1, 1, 3), dtype=np.uint8).astype(np.float32)
        random_color = np.broadcast_to(random_color, img_np.shape)

        # Elegir aleatoriamente un efecto para este ciclo
        efecto = random.choice(efectos)

        def make_frame_factory(img_np, random_color, efecto):
            def make_frame(t):
                cycle_pos = (t % cycle_duration) / cycle_duration
                if cycle_pos < 0.5:
                    alpha = cycle_pos * 2
                else:
                    alpha = (1 - cycle_pos) * 2

                pil_img = Image.fromarray(img_np.astype(np.uint8))

                if efecto == "color":
                    # Degradación de color
                    frame = img_np * (1 - alpha) + random_color * alpha
                    return np.clip(frame, 0, 255).astype(np.uint8)
                elif efecto == "brillo":
                    # Brillo cíclico
                    brightness = 0.5 + 0.5 * np.sin(2 * np.pi * cycle_pos)
                    enhancer = ImageEnhance.Brightness(pil_img)
                    pil_img = enhancer.enhance(brightness)
                    return np.array(pil_img)
                elif efecto == "saturacion":
                    # Saturación cíclica
                    sat_factor = 0.5 + 0.5 * np.cos(2 * np.pi * cycle_pos)
                    enhancer = ImageEnhance.Color(pil_img)
                    pil_img = enhancer.enhance(sat_factor)
                    return np.array(pil_img)
                elif efecto == "desenfoque":
                    # Desenfoque progresivo
                    blur_radius = 0 + 8 * alpha
                    if blur_radius > 0.1:
                        pil_img = pil_img.filter(ImageFilter.GaussianBlur(radius=blur_radius))
                    return np.array(pil_img)
                elif efecto == "rotacion":
                    # Rotación suave
                    angle = 10 * np.sin(2 * np.pi * cycle_pos)
                    pil_img = pil_img.rotate(angle, resample=Image.BICUBIC, expand=False)
                    return np.array(pil_img)
                elif efecto == "zoom":
                    # Zoom in/out
                    zoom = 1 + 0.1 * np.sin(2 * np.pi * cycle_pos)
                    if zoom != 1:
                        w, h = pil_img.size
                        new_w, new_h = int(w / zoom), int(h / zoom)
                        pil_img_zoom = pil_img.resize((new_w, new_h), resample=Image.LANCZOS)
                        background = Image.new("RGB", (w, h), (0, 0, 0))
                        x = (w - new_w) // 2
                        y = (h - new_h) // 2
                        background.paste(pil_img_zoom, (x, y))
                        pil_img = background
                    return np.array(pil_img)
                else:
                    # Sin efecto (devolver imagen original)
                    return img_np.astype(np.uint8)
            return make_frame

        # Clip de degradación
        degrade_clip = VideoClip(
            make_frame=make_frame_factory(img_np, random_color, efecto),
            duration=cycle_duration
        )
        clips.append(degrade_clip)

    # Si sobra tiempo, agregar un último ciclo con imagen aleatoria
    if remainder > 0:
        imagen_path = random.choice(imagenes_path)
        imagen_redimensionada = redimensionar_imagen(imagen_path)
        temp_files.append(imagen_redimensionada)
        img = Image.open(imagen_redimensionada).convert("RGB")
        img_np = np.array(img).astype(np.float32)

        if remainder <= static_duration:
            static_clip = ImageClip(imagen_redimensionada).set_duration(remainder)
            clips.append(static_clip)
        else:
            static_clip = ImageClip(imagen_redimensionada).set_duration(static_duration)
            clips.append(static_clip)
            random_color = np.random.randint(0, 256, size=(1, 1, 3), dtype=np.uint8).astype(np.float32)
            random_color = np.broadcast_to(random_color, img_np.shape)
            # Elegir aleatoriamente un efecto para el último ciclo
            efecto = random.choice(efectos)
            def make_frame_last(t):
                cycle_pos = (t % (remainder - static_duration)) / (remainder - static_duration)
                if cycle_pos < 0.5:
                    alpha = cycle_pos * 2
                else:
                    alpha = (1 - cycle_pos) * 2

                pil_img = Image.fromarray(img_np.astype(np.uint8))

                if efecto == "color":
                    frame = img_np * (1 - alpha) + random_color * alpha
                    return np.clip(frame, 0, 255).astype(np.uint8)
                elif efecto == "brillo":
                    brightness = 0.5 + 0.5 * np.sin(2 * np.pi * cycle_pos)
                    enhancer = ImageEnhance.Brightness(pil_img)
                    pil_img = enhancer.enhance(brightness)
                    return np.array(pil_img)
                elif efecto == "saturacion":
                    sat_factor = 0.5 + 0.5 * np.cos(2 * np.pi * cycle_pos)
                    enhancer = ImageEnhance.Color(pil_img)
                    pil_img = enhancer.enhance(sat_factor)
                    return np.array(pil_img)
                elif efecto == "desenfoque":
                    blur_radius = 0 + 8 * alpha
                    if blur_radius > 0.1:
                        pil_img = pil_img.filter(ImageFilter.GaussianBlur(radius=blur_radius))
                    return np.array(pil_img)
                elif efecto == "rotacion":
                    angle = 10 * np.sin(2 * np.pi * cycle_pos)
                    pil_img = pil_img.rotate(angle, resample=Image.BICUBIC, expand=False)
                    return np.array(pil_img)
                elif efecto == "zoom":
                    zoom = 1 + 0.1 * np.sin(2 * np.pi * cycle_pos)
                    if zoom != 1:
                        w, h = pil_img.size
                        new_w, new_h = int(w / zoom), int(h / zoom)
                        pil_img_zoom = pil_img.resize((new_w, new_h), resample=Image.LANCZOS)
                        background = Image.new("RGB", (w, h), (0, 0, 0))
                        x = (w - new_w) // 2
                        y = (h - new_h) // 2
                        background.paste(pil_img_zoom, (x, y))
                        pil_img = background
                    return np.array(pil_img)
                else:
                    return img_np.astype(np.uint8)
            degrade_clip = VideoClip(make_frame=make_frame_last, duration=remainder - static_duration)
            clips.append(degrade_clip)

    # Concatenar todos los clips
    final_video = concatenate_videoclips(clips, method="compose")
    final_video = final_video.set_audio(audio.subclip(0, final_video.duration))

    # Seleccionar la carpeta de destino
    carpeta_destino = filedialog.askdirectory()
    if not carpeta_destino:
        return

    output_path = os.path.join(carpeta_destino, "output_video.mp4")
    final_video.write_videofile(output_path, fps=24, codec='mpeg4', audio_codec='aac')

    # Eliminar imágenes temporales
    for temp_file in temp_files:
        if os.path.exists(temp_file):
            os.remove(temp_file)

    messagebox.showinfo("Éxito", f"Video creado exitosamente en:\n{output_path}")

# Crear la ventana principal
root = Tk()
root.title("Crear Video desde Imagen y Audio")
root.geometry("600x500")

# Variables globales
imagenes_path = None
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