import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import subprocess
import os
import threading

class VideoCreatorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Creador de Videos 9:16")
        self.root.geometry("500x400")
        
        # Variables
        self.image_path = ""
        self.audio_path = ""
        self.output_path = ""
        
        # Interfaz
        self.create_widgets()
    
    def create_widgets(self):
        # Frame principal
        main_frame = tk.Frame(self.root, padx=20, pady=20)
        main_frame.pack(expand=True, fill=tk.BOTH)
        
        # Botón para seleccionar imagen
        self.btn_select_image = tk.Button(
            main_frame, 
            text="Seleccionar Imagen (9:16)", 
            command=self.select_image,
            height=2,
            bg="#4CAF50",
            fg="white"
        )
        self.btn_select_image.pack(fill=tk.X, pady=5)
        
        # Etiqueta para mostrar imagen seleccionada
        self.lbl_image = tk.Label(main_frame, text="No se ha seleccionado imagen")
        self.lbl_image.pack(pady=5)
        
        # Botón para seleccionar audio
        self.btn_select_audio = tk.Button(
            main_frame, 
            text="Seleccionar Audio", 
            command=self.select_audio,
            height=2,
            bg="#2196F3",
            fg="white"
        )
        self.btn_select_audio.pack(fill=tk.X, pady=5)
        
        # Etiqueta para mostrar audio seleccionado
        self.lbl_audio = tk.Label(main_frame, text="No se ha seleccionado audio")
        self.lbl_audio.pack(pady=5)
        
        # Botón para crear video
        self.btn_create_video = tk.Button(
            main_frame, 
            text="Crear Video", 
            command=self.start_creation_process,
            height=2,
            bg="#FF5722",
            fg="white",
            state=tk.DISABLED
        )
        self.btn_create_video.pack(fill=tk.X, pady=10)
        
        # Barra de progreso
        self.progress = tk.Label(main_frame, text="", fg="blue")
        self.progress.pack(pady=5)
    
    def select_image(self):
        filetypes = (
            ('Imágenes', '*.jpg *.jpeg *.png'),
            ('Todos los archivos', '*.*')
        )
        self.image_path = filedialog.askopenfilename(title="Seleccionar imagen", filetypes=filetypes)
        
        if self.image_path:
            self.lbl_image.config(text=f"Imagen: {os.path.basename(self.image_path)}")
            
            # Mostrar vista previa de la imagen
            try:
                img = Image.open(self.image_path)
                img.thumbnail((200, 355))  # Mantener relación 9:16 en miniatura
                photo = ImageTk.PhotoImage(img)
                self.lbl_image.config(image=photo)
                self.lbl_image.image = photo  # Guardar referencia
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo cargar la imagen: {e}")
        
        self.check_ready()
    
    def select_audio(self):
        filetypes = (
            ('Archivos de audio', '*.mp3 *.wav *.ogg'),
            ('Todos los archivos', '*.*')
        )
        self.audio_path = filedialog.askopenfilename(title="Seleccionar audio", filetypes=filetypes)
        
        if self.audio_path:
            self.lbl_audio.config(text=f"Audio: {os.path.basename(self.audio_path)}")
        
        self.check_ready()
    
    def check_ready(self):
        if self.image_path and self.audio_path:
            self.btn_create_video.config(state=tk.NORMAL)
        else:
            self.btn_create_video.config(state=tk.DISABLED)
    
    def start_creation_process(self):
        self.output_path = filedialog.asksaveasfilename(
            defaultextension=".mp4",
            filetypes=[("Videos MP4", "*.mp4")],
            title="Guardar video como"
        )
        
        if not self.output_path:
            return  # Usuario canceló
        
        # Deshabilitar botones durante la creación
        self.btn_select_image.config(state=tk.DISABLED)
        self.btn_select_audio.config(state=tk.DISABLED)
        self.btn_create_video.config(state=tk.DISABLED)
        self.progress.config(text="Procesando...")
        
        # Ejecutar en un hilo separado para no bloquear la interfaz
        threading.Thread(target=self.create_video, daemon=True).start()
    
    def create_video(self):
        try:
            # Obtener duración del audio usando ffprobe
            cmd = [
                'ffprobe',
                '-v', 'error',
                '-show_entries', 'format=duration',
                '-of', 'default=noprint_wrappers=1:nokey=1',
                self.audio_path
            ]
            result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            duration = float(result.stdout.strip())
            
            # Crear video usando ffmpeg
            ffmpeg_cmd = [
                'ffmpeg',
                '-loop', '1',
                '-i', self.image_path,
                '-i', self.audio_path,
                '-c:v', 'libx264',
                '-t', str(duration),
                '-vf', 'scale=720:1280:force_original_aspect_ratio=decrease,pad=720:1280:(ow-iw)/2:(oh-ih)/2,setsar=1',
                '-c:a', 'aac',
                '-strict', 'experimental',
                '-shortest',
                '-pix_fmt', 'yuv420p',
                self.output_path
            ]
            
            process = subprocess.Popen(
                ffmpeg_cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                universal_newlines=True
            )
            
            # Mostrar progreso
            for line in process.stdout:
                if 'frame=' in line:
                    self.progress.config(text=line.strip())
                    self.root.update()
            
            if process.wait() == 0:
                messagebox.showinfo("Éxito", f"Video creado exitosamente:\n{self.output_path}")
            else:
                messagebox.showerror("Error", "Hubo un problema al crear el video")
        
        except Exception as e:
            messagebox.showerror("Error", f"Ocurrió un error: {str(e)}")
        
        finally:
            # Restaurar estado de los botones
            self.btn_select_image.config(state=tk.NORMAL)
            self.btn_select_audio.config(state=tk.NORMAL)
            self.btn_create_video.config(state=tk.NORMAL)
            self.progress.config(text="")

if __name__ == "__main__":
    root = tk.Tk()
    app = VideoCreatorApp(root)
    root.mainloop()