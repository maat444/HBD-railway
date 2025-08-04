import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import subprocess
import os
from datetime import timedelta
import threading

class VideoTrimmerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Recortador de Videos (Max 13s)")
        self.root.geometry("600x400")
        
        # Variables
        self.input_path = ""
        self.output_folder = ""
        self.max_duration = 13  # Duración máxima fija de 13 segundos
        self.video_info = {}
        
        # Interfaz
        self.create_widgets()
    
    def create_widgets(self):
        # Frame principal
        main_frame = tk.Frame(self.root, padx=20, pady=20)
        main_frame.pack(expand=True, fill=tk.BOTH)
        
        # Botón para seleccionar video
        self.btn_select_video = tk.Button(
            main_frame, 
            text="Seleccionar Video", 
            command=self.select_video,
            height=2,
            bg="#4CAF50",
            fg="white"
        )
        self.btn_select_video.pack(fill=tk.X, pady=5)
        
        # Etiqueta para mostrar video seleccionado
        self.lbl_video = tk.Label(main_frame, text="No se ha seleccionado video", wraplength=550)
        self.lbl_video.pack(pady=5)
        
        # Frame para información del video
        info_frame = tk.Frame(main_frame)
        info_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(info_frame, text="Duración total:").grid(row=0, column=0, sticky="w")
        self.lbl_total_duration = tk.Label(info_frame, text="00:00:00")
        self.lbl_total_duration.grid(row=0, column=1, sticky="w")
        
        tk.Label(info_frame, text="Formato:").grid(row=1, column=0, sticky="w")
        self.lbl_format = tk.Label(info_frame, text="N/A")
        self.lbl_format.grid(row=1, column=1, sticky="w")
        
        tk.Label(info_frame, text="Resolución:").grid(row=2, column=0, sticky="w")
        self.lbl_resolution = tk.Label(info_frame, text="N/A")
        self.lbl_resolution.grid(row=2, column=1, sticky="w")
        
        # Frame para información de recorte
        settings_frame = tk.Frame(main_frame)
        settings_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(settings_frame, text="Duración máxima por clip:").grid(row=0, column=0, sticky="w")
        tk.Label(settings_frame, text="13 segundos (fijo)", fg="red").grid(row=0, column=1, sticky="w")
        
        # Botón para seleccionar carpeta de salida
        self.btn_select_output = tk.Button(
            main_frame, 
            text="Seleccionar Carpeta de Salida", 
            command=self.select_output_folder,
            height=2,
            bg="#2196F3",
            fg="white"
        )
        self.btn_select_output.pack(fill=tk.X, pady=5)
        
        # Etiqueta para mostrar carpeta de salida
        self.lbl_output = tk.Label(main_frame, text="No se ha seleccionado carpeta de salida", wraplength=550)
        self.lbl_output.pack(pady=5)
        
        # Barra de progreso
        self.progress = ttk.Progressbar(main_frame, orient=tk.HORIZONTAL, mode='determinate')
        self.progress.pack(fill=tk.X, pady=5)
        
        # Etiqueta de estado
        self.lbl_status = tk.Label(main_frame, text="", fg="blue")
        self.lbl_status.pack(pady=5)
        
        # Botón para recortar video
        self.btn_trim = tk.Button(
            main_frame, 
            text="Recortar Video en Clips de 13s", 
            command=self.start_trim_process,
            height=2,
            bg="#FF5722",
            fg="white",
            state=tk.DISABLED
        )
        self.btn_trim.pack(fill=tk.X, pady=10)
    
    def select_video(self):
        filetypes = (
            ('Archivos de video', '*.mp4 *.avi *.mov *.mkv *.flv *.wmv'),
            ('Todos los archivos', '*.*')
        )
        self.input_path = filedialog.askopenfilename(title="Seleccionar video", filetypes=filetypes)
        
        if self.input_path:
            self.lbl_video.config(text=f"Video seleccionado: {os.path.basename(self.input_path)}")
            self.get_video_info()
        
        self.check_ready()
    
    def select_output_folder(self):
        self.output_folder = filedialog.askdirectory(title="Seleccionar carpeta de salida")
        
        if self.output_folder:
            self.lbl_output.config(text=f"Carpeta de salida: {self.output_folder}")
        
        self.check_ready()
    
    def get_video_info(self):
        if not self.input_path:
            return
        
        try:
            # Comando para obtener duración
            cmd_duration = [
                'ffprobe',
                '-v', 'error',
                '-show_entries', 'format=duration',
                '-of', 'default=noprint_wrappers=1:nokey=1',
                self.input_path
            ]
            
            # Comando para obtener información del stream de video
            cmd_stream = [
                'ffprobe',
                '-v', 'error',
                '-select_streams', 'v:0',
                '-show_entries', 'stream=codec_name,width,height',
                '-of', 'default=noprint_wrappers=1:nokey=1',
                self.input_path
            ]
            
            # Obtener duración
            result = subprocess.run(cmd_duration, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            duration = float(result.stdout.strip())
            
            # Obtener información del stream
            result = subprocess.run(cmd_stream, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            stream_info = result.stdout.strip().split('\n')
            
            self.video_info = {
                'duration': duration,
                'codec': stream_info[0],
                'width': stream_info[1],
                'height': stream_info[2]
            }
            
            # Actualizar la interfaz
            duration_str = str(timedelta(seconds=round(duration)))
            self.lbl_total_duration.config(text=duration_str)
            self.lbl_format.config(text=self.video_info['codec'])
            self.lbl_resolution.config(text=f"{self.video_info['width']}x{self.video_info['height']}")
            
            # Calcular y mostrar número estimado de clips
            num_clips = int(duration // self.max_duration) + (1 if duration % self.max_duration > 0 else 0)
            self.lbl_status.config(text=f"Se crearán aproximadamente {num_clips} clips de máximo 13 segundos")
            
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo obtener información del video: {e}")
            self.video_info = {}
    
    def check_ready(self):
        if self.input_path and self.output_folder:
            self.btn_trim.config(state=tk.NORMAL)
        else:
            self.btn_trim.config(state=tk.DISABLED)
    
    def start_trim_process(self):
        # Deshabilitar botones durante el proceso
        self.btn_select_video.config(state=tk.DISABLED)
        self.btn_select_output.config(state=tk.DISABLED)
        self.btn_trim.config(state=tk.DISABLED)
        self.lbl_status.config(text="Procesando...")
        self.progress['value'] = 0
        self.root.update()
        
        # Ejecutar en un hilo separado
        threading.Thread(target=self.trim_video, daemon=True).start()
    
    def trim_video(self):
        try:
            total_duration = float(self.video_info['duration'])
            num_clips = int(total_duration // self.max_duration) + (1 if total_duration % self.max_duration > 0 else 0)
            
            base_name = os.path.splitext(os.path.basename(self.input_path))[0]
            
            for i in range(num_clips):
                start_time = i * self.max_duration
                end_time = min((i + 1) * self.max_duration, total_duration)
                clip_duration = end_time - start_time
                
                output_path = os.path.join(
                    self.output_folder,
                    f"{base_name}_part{i+1:03d}.mp4"
                )
                
                cmd = [
                    'ffmpeg',
                    '-ss', str(start_time),
                    '-i', self.input_path,
                    '-t', str(clip_duration),
                    '-c', 'copy',
                    '-avoid_negative_ts', '1',
                    output_path
                ]
                
                self.lbl_status.config(text=f"Creando clip {i+1} de {num_clips} ({clip_duration:.2f}s)...")
                self.progress['value'] = (i / num_clips) * 100
                self.root.update()
                
                subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
            
            self.progress['value'] = 100
            self.lbl_status.config(text=f"¡Proceso completado! Se crearon {num_clips} clips de máximo 13 segundos.")
            messagebox.showinfo("Éxito", f"Se crearon {num_clips} clips en:\n{self.output_folder}")
        
        except subprocess.CalledProcessError as e:
            messagebox.showerror("Error", f"Error al procesar el video: {e.stderr.decode()}")
        except Exception as e:
            messagebox.showerror("Error", f"Ocurrió un error: {str(e)}")
        finally:
            self.btn_select_video.config(state=tk.NORMAL)
            self.btn_select_output.config(state=tk.NORMAL)
            self.btn_trim.config(state=tk.NORMAL)

if __name__ == "__main__":
    root = tk.Tk()
    app = VideoTrimmerApp(root)
    root.mainloop()