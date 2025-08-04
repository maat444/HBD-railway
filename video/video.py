import tkinter as tk
from tkinter import filedialog, messagebox, ttk, Toplevel
from moviepy.editor import ImageClip, AudioFileClip, concatenate_audioclips
from PIL import Image, ImageTk
import os
import threading
import datetime
import pygame
from PIL import Image, ImageDraw
import numpy as np
from pydub import AudioSegment
import io
import wave

class VideoCreator:
    def __init__(self, root):
        self.root = root
        self.root.title("Creador de Videos")
        self.root.geometry("1000x650")
        self.root.configure(bg='#f0f0f0')
        
        # Variables de estado
        self.audio_clips = []
        self.total_duration = 0
        self.image_path = None
        self.current_resized_image = None
        self.is_processing = False
        
        # Inicializar mixer de pygame
        pygame.mixer.init()
        
        # Configuración de resoluciones
        self.resolutions = {
            "4K (3840x2160)": (3840, 2160),
            "2K (2560x1440)": (2560, 1440),
            "Full HD (1920x1080)": (1920, 1080),
            "HD (1280x720)": (1280, 720),
            "Original": None
        }
        self.selected_resolution = tk.StringVar(value="Full HD (1920x1080)")
        
        self.create_widgets()
    
    def create_widgets(self):
        # Frame principal con padding y color de fondo
        main_frame = tk.Frame(self.root, padx=20, pady=20, bg='#f0f0f0')
        main_frame.pack(expand=True, fill='both')
        
        # Frame izquierdo para controles
        left_frame = tk.Frame(main_frame, bg='#f0f0f0')
        left_frame.pack(side='left', fill='y', padx=(0, 10))
        
        # Frame derecho para la vista previa
        right_frame = tk.Frame(main_frame, bg='#f0f0f0')
        right_frame.pack(side='right', fill='both', expand=True)
        
        # Sección de Audio
        audio_frame = tk.LabelFrame(left_frame, text="Lista de Audio", padx=10, pady=10, bg='#f0f0f0')
        audio_frame.pack(fill='x', pady=10)
        
        # Frame para la lista de audios
        self.audio_list_frame = tk.Frame(audio_frame, bg='#f0f0f0')
        self.audio_list_frame.pack(fill='x', expand=True)
        
        # Scrollbar para la lista de audios
        audio_scroll = tk.Scrollbar(self.audio_list_frame)
        audio_scroll.pack(side='right', fill='y')
        
        # Lista de audios
        self.audio_listbox = tk.Listbox(
            self.audio_list_frame,
            height=6,
            selectmode='extended',
            yscrollcommand=audio_scroll.set,
            bg='white'
        )
        self.audio_listbox.pack(fill='x', expand=True)
        audio_scroll.config(command=self.audio_listbox.yview)
        
        # Frame para botones de audio
        audio_buttons_frame = tk.Frame(audio_frame, bg='#f0f0f0')
        audio_buttons_frame.pack(fill='x', pady=(5, 0))
        
        # Botones para manipular la lista de audio
        tk.Button(
            audio_buttons_frame,
            text="Agregar Audio",
            command=self.add_audio,
            bg='#4CAF50',
            fg='white',
            relief='flat'
        ).pack(side='left', padx=2)
        
        tk.Button(
            audio_buttons_frame,
            text="Eliminar Seleccionado",
            command=self.remove_audio,
            bg='#f44336',
            fg='white',
            relief='flat'
        ).pack(side='left', padx=2)
        
        tk.Button(
            audio_buttons_frame,
            text="Mover Arriba ↑",
            command=lambda: self.move_audio(-1),
            bg='#2196F3',
            fg='white',
            relief='flat'
        ).pack(side='left', padx=2)
        
        tk.Button(
            audio_buttons_frame,
            text="Mover Abajo ↓",
            command=lambda: self.move_audio(1),
            bg='#2196F3',
            fg='white',
            relief='flat'
        ).pack(side='left', padx=2)
        
        # Label para mostrar duración total
        self.duration_label = tk.Label(
            audio_frame,
            text="Duración total: 0:00:00",
            bg='#f0f0f0'
        )
        self.duration_label.pack(pady=(5, 0))
        
        # Sección de Imagen
        image_frame = tk.LabelFrame(left_frame, text="Imagen", padx=10, pady=10, bg='#f0f0f0')
        image_frame.pack(fill='x', pady=10)
        
        self.image_label = tk.Label(image_frame, text="Ninguna imagen seleccionada",
                                  bg='#f0f0f0', wraplength=300)
        self.image_label.pack(side='left', padx=5)
        
        self.image_button = tk.Button(image_frame, text="Seleccionar Imagen",
                                    command=self.select_image,
                                    bg='#2196F3', fg='white',
                                    relief='flat', padx=10)
        self.image_button.pack(side='right', padx=5)
        
        # Agregar frame para opciones de redimensionamiento
        resize_frame = tk.LabelFrame(left_frame, text="Resolución de Video", 
                                   padx=10, pady=10, bg='#f0f0f0')
        resize_frame.pack(fill='x', pady=10)

        # Dropdown para seleccionar resolución
        resolution_label = tk.Label(resize_frame, text="Seleccionar resolución:",
                                  bg='#f0f0f0')
        resolution_label.pack(anchor='w', pady=(0, 5))

        self.resolution_dropdown = ttk.Combobox(
            resize_frame,
            textvariable=self.selected_resolution,
            values=list(self.resolutions.keys()),
            state='readonly'
        )
        self.resolution_dropdown.pack(fill='x', pady=(0, 5))
        
        # Información de resolución
        self.resolution_info = tk.Label(resize_frame, text="", bg='#f0f0f0')
        self.resolution_info.pack(pady=5)
        
        # Vincular evento de cambio de resolución
        self.resolution_dropdown.bind('<<ComboboxSelected>>', self.on_resolution_change)
        
        # Frame para vista previa y botones
        preview_frame = tk.LabelFrame(right_frame, text="Vista Previa", padx=10, pady=10, bg='#f0f0f0')
        preview_frame.pack(fill='both', expand=True)
        
        self.preview_label = tk.Label(preview_frame, bg='#e0e0e0')
        self.preview_label.pack(fill='both', expand=True)
        
        # Frame para botones de imagen
        buttons_frame = tk.Frame(preview_frame, bg='#f0f0f0')
        buttons_frame.pack(pady=10)
        
        # Botón para ver imagen completa
        self.full_view_button = tk.Button(
            buttons_frame,
            text="Ver Imagen Completa",
            command=self.show_full_image,
            bg='#9C27B0',
            fg='white',
            relief='flat',
            state='disabled'  # Inicialmente deshabilitado
        )
        self.full_view_button.pack(side='left', padx=5)
        
        # Botón para descargar imagen
        self.save_image_button = tk.Button(
            buttons_frame,
            text="Descargar Imagen (Nueva Resolución)",
            command=lambda: self.save_resized_image(self.current_resized_image),
            bg='#2196F3',
            fg='white',
            relief='flat',
            state='disabled'  # Inicialmente deshabilitado
        )
        self.save_image_button.pack(side='left', padx=5)
        
        # Botón para recortar imagen
        self.crop_button = tk.Button(
            buttons_frame,
            text="Recortar Imagen",
            command=self.show_crop_window,
            bg='#FF5722',
            fg='white',
            relief='flat',
            state='disabled'  # Inicialmente deshabilitado
        )
        self.crop_button.pack(side='left', padx=5)
        
                # Frame para el botón de crear video
        create_video_frame = tk.Frame(preview_frame, bg='#f0f0f0')
        create_video_frame.pack(fill='x', pady=10)
        
        # Botón para crear video
        self.create_video_button = tk.Button(
            create_video_frame,
            text="CREAR VIDEO",
            command=self.create_video_thread,
            bg='#4CAF50',
            fg='white',
            font=('Arial', 12, 'bold'),
            relief='flat',
            height=2,
            state='disabled'
        )
        self.create_video_button.pack(fill='x', padx=20)
        
        # Etiqueta de estado para el botón
        self.status_label = tk.Label(
            create_video_frame,
            text="Agrega una imagen y al menos un audio para crear el video",
            fg='#666666',
            bg='#f0f0f0',
            font=('Arial', 9)
        )
        self.status_label.pack(pady=(5,0))
        
        # Barra de progreso
        self.progress_frame = tk.LabelFrame(left_frame, text="Progreso", padx=10, pady=10, bg='#f0f0f0')
        self.progress_frame.pack(fill='x', pady=10)
        
        self.progress_bar = ttk.Progressbar(
            self.progress_frame,
            orient='horizontal',
            length=300,
            mode='determinate'
        )
        self.progress_bar.pack(fill='x', padx=5)
        
        self.progress_label = tk.Label(self.progress_frame, text="", bg='#f0f0f0')
        self.progress_label.pack(pady=5)
        
        # Agregar frame para previsualización de audio
        preview_audio_frame = tk.LabelFrame(
            audio_frame,
            text="Previsualización de Audio",
            padx=10, pady=10,
            bg='#f0f0f0'
        )
        preview_audio_frame.pack(fill='x', pady=5)
        
        # Canvas para la forma de onda
        self.waveform_canvas = tk.Canvas(
            preview_audio_frame,
            height=100,
            bg='white',
            highlightthickness=1,
            highlightbackground='#cccccc'
        )
        self.waveform_canvas.pack(fill='x', pady=5)
        
        # Frame para controles de audio
        audio_controls = tk.Frame(preview_audio_frame, bg='#f0f0f0')
        audio_controls.pack(fill='x')
        
        # Botones de control
        self.play_button = tk.Button(
            audio_controls,
            text="▶ Reproducir",
            command=self.play_selected_audio,
            bg='#4CAF50',
            fg='white',
            relief='flat',
            state='disabled'
        )
        self.play_button.pack(side='left', padx=2)
        
        self.stop_button = tk.Button(
            audio_controls,
            text="⏹ Detener",
            command=self.stop_audio,
            bg='#f44336',
            fg='white',
            relief='flat',
            state='disabled'
        )
        self.stop_button.pack(side='left', padx=2)
        
        # Etiqueta para tiempo de reproducción
        self.time_label = tk.Label(
            audio_controls,
            text="00:00 / 00:00",
            bg='#f0f0f0'
        )
        self.time_label.pack(side='right', padx=5)
        
        # Vincular selección de audio
        self.audio_listbox.bind('<<ListboxSelect>>', self.on_audio_select)
        
        # Frame para opciones de imagen
        image_options_frame = tk.LabelFrame(left_frame, text="Opciones de Imagen", 
                                          padx=10, pady=10, bg='#f0f0f0')
        image_options_frame.pack(fill='x', pady=10)
        
        # Proporciones predefinidas
        aspect_frame = tk.Frame(image_options_frame, bg='#f0f0f0')
        aspect_frame.pack(fill='x', pady=5)
        
        tk.Label(
            aspect_frame,
            text="Proporción:",
            bg='#f0f0f0'
        ).pack(side='left')
        
        self.aspect_ratio = tk.StringVar(value="Original")
        aspect_ratios = ["Original", "16:9", "4:3", "1:1", "9:16", "3:4"]
        
        aspect_combo = ttk.Combobox(
            aspect_frame,
            textvariable=self.aspect_ratio,
            values=aspect_ratios,
            state='readonly',
            width=10
        )
        aspect_combo.pack(side='left', padx=5)
        aspect_combo.bind('<<ComboboxSelected>>', self.apply_aspect_ratio)
        
        # Rotación
        rotation_frame = tk.Frame(image_options_frame, bg='#f0f0f0')
        rotation_frame.pack(fill='x', pady=5)
        
        tk.Label(
            rotation_frame,
            text="Rotación:",
            bg='#f0f0f0'
        ).pack(side='left')
        
        tk.Button(
            rotation_frame,
            text="↺ 90°",
            command=lambda: self.rotate_image(-90),
            bg='#2196F3',
            fg='white',
            relief='flat',
            width=5
        ).pack(side='left', padx=2)
        
        tk.Button(
            rotation_frame,
            text="↻ 90°",
            command=lambda: self.rotate_image(90),
            bg='#2196F3',
            fg='white',
            relief='flat',
            width=5
        ).pack(side='left', padx=2)
        
        tk.Button(
            rotation_frame,
            text="↻ 180°",
            command=lambda: self.rotate_image(180),
            bg='#2196F3',
            fg='white',
            relief='flat',
            width=5
        ).pack(side='left', padx=2)

        # Actualizar el método que verifica si podemos crear el video
    def update_create_button_state(self):
        self.create_button.config(state='normal' if self.image_loaded and self.audio_loaded else 'disabled')

        """Habilita el botón de crear video si tenemos imagen y audio"""
        if hasattr(self, 'current_resized_image') and self.audio_clips:
            self.create_video_button.config(state='normal')
        else:
            self.create_video_button.config(state='disabled')

    def update_progress(self, progress):
        self.progress_bar['value'] = progress
        self.progress_label.config(text=f"Progreso: {progress}%")
        self.root.update_idletasks()
    
    def create_video_thread(self):
        """Inicia el proceso de creación de video en un hilo separado"""
        if not self.audio_clips or not self.image_path:
            messagebox.showerror(
                "Error",
                "Por favor selecciona al menos un audio y una imagen"
            )
            return
            
        try:
            # Solicitar ubicación para guardar el video
            output_path = filedialog.asksaveasfilename(
                defaultextension=".mp4",
                filetypes=[
                    ("Video MP4", "*.mp4"),
                    ("Video MKV", "*.mkv"),
                    ("Video AVI", "*.avi")
                ],
                title="Guardar Video Como"
            )
            
            if output_path:
                # Configurar la barra de progreso
                self.progress_window = Toplevel(self.root)
                self.progress_window.title("Creando Video")
                self.progress_window.geometry("400x150")
                self.progress_window.transient(self.root)
                
                # Centrar ventana
                self.progress_window.update_idletasks()
                width = self.progress_window.winfo_width()
                height = self.progress_window.winfo_height()
                x = (self.root.winfo_screenwidth() // 2) - (width // 2)
                y = (self.root.winfo_screenheight() // 2) - (height // 2)
                self.progress_window.geometry(f'+{x}+{y}')
                
                # Etiqueta de estado
                self.status_label = tk.Label(
                    self.progress_window,
                    text="Preparando archivos...",
                    pady=10
                )
                self.status_label.pack()
                
                # Barra de progreso
                self.progress_bar = ttk.Progressbar(
                    self.progress_window,
                    length=300,
                    mode='determinate'
                )
                self.progress_bar.pack(pady=10)
                
                # Botón cancelar
                self.cancel_button = tk.Button(
                    self.progress_window,
                    text="Cancelar",
                    command=self.cancel_video_creation,
                    bg='#f44336',
                    fg='white'
                )
                self.cancel_button.pack(pady=5)
                
                # Variable para controlar cancelación
                self.cancel_creation = False
                
                # Iniciar proceso en un hilo separado
                self.video_thread = threading.Thread(
                    target=self.create_video,
                    args=(output_path,)
                )
                self.video_thread.start()
                
                # Monitorear el progreso
                self.root.after(100, self.check_video_progress)
        
        except Exception as e:
            messagebox.showerror("Error", f"Error al iniciar la creación: {str(e)}")

    def create_video(self, output_path):
        """Proceso mejorado de creación de video"""
        try:
            if not self.audio_clips or not self.current_resized_image:
                raise ValueError("Se requiere imagen y audio para crear el video")

            # Actualizar estado
            self.status_label.config(text="Preparando archivos...")
            self.progress_bar['value'] = 0
            
            # Convertir imagen a array numpy
            image_array = np.array(self.current_resized_image)
            
            # Crear clip de imagen
            image_clip = ImageClip(image_array)
            
            # Combinar audios
            audio_clips = []
            total_duration = 0
            
            for clip_info in self.audio_clips:
                audio_clip = AudioFileClip(clip_info['path'])
                audio_clips.append(audio_clip)
                total_duration += audio_clip.duration
            
            # Concatenar audios
            final_audio = concatenate_audioclips(audio_clips)
            
            # Ajustar duración de la imagen al audio
            image_clip = image_clip.set_duration(total_duration)
            
            # Combinar video y audio
            final_clip = image_clip.set_audio(final_audio)
            
            # Escribir video con barra de progreso
            self.status_label.config(text="Generando video...")
            final_clip.write_videofile(
                output_path,
                fps=30,
                codec='libx264',
                audio_codec='aac',
                threads=4,
                preset='medium',
                bitrate='5000k',
                logger=None
            )
            
            # Limpiar recursos
            final_audio.close()
            for clip in audio_clips:
                clip.close()
            image_clip.close()
            final_clip.close()
            
            return True
            
        except Exception as e:
            messagebox.showerror("Error", f"Error creando video: {str(e)}")
            return False

    def cancel_video_creation(self):
        """Cancela la creación del video"""
        self.cancel_creation = True
        self.status_label.config(text="Cancelando...")
        self.cancel_button.config(state='disabled')

    def check_video_progress(self):
        """Monitorea el progreso de la creación del video"""
        if self.video_thread.is_alive():
            self.root.after(100, self.check_video_progress)
        elif not self.cancel_creation:
            self.progress_window.destroy()

    def show_video_info(self, video_path):
        """Muestra información del video creado"""
        try:
            size = os.path.getsize(video_path) / (1024 * 1024)  # Tamaño en MB
            duration = sum(clip['duration'] for clip in self.audio_clips)
            
            info = (
                f"Video creado exitosamente:\n\n"
                f"Ubicación: {video_path}\n"
                f"Tamaño: {size:.2f} MB\n"
                f"Duración: {str(datetime.timedelta(seconds=int(duration)))}\n"
                f"Resolución: {self.current_resized_image.width}x"
                f"{self.current_resized_image.height}\n\n"
                f"¿Deseas abrir la carpeta que contiene el video?"
            )
            
            if messagebox.askyesno("Información del Video", info):
                folder_path = os.path.dirname(video_path)
                os.startfile(folder_path)  # Windows
                # Para otros sistemas:
                # subprocess.Popen(['xdg-open', folder_path])  # Linux
                # subprocess.Popen(['open', folder_path])      # MacOS
                
        except Exception as e:
            messagebox.showerror(
                "Error",
                f"Error al mostrar información del video: {str(e)}"
            )

    def select_audio(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("Archivos de audio", "*.mp3 *.wav")]
        )
        if file_path:
            self.audio_path = file_path
            audio = AudioFileClip(file_path)
            self.audio_duration = audio.duration
            audio.close()
            self.audio_label.config(
                text=f"Audio seleccionado: {os.path.basename(file_path)}\nDuración: {int(self.audio_duration)} segundos"
            )
    
    def select_image(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("Archivos de imagen", "*.jpg *.jpeg *.png")]
        )
        if file_path:
            self.image_path = file_path
            self.image_label.config(text=f"Imagen seleccionada: {os.path.basename(file_path)}")
            self.update_preview_image(file_path)
        
        self.image_loaded = True
        self.update_create_button_state()
    
    
    def update_preview_image(self, image_path):
        """Actualiza la vista previa con la resolución seleccionada"""
        try:
            # Cargar imagen original
            original_image = Image.open(image_path)
            
            # Mostrar dimensiones originales
            original_dimensions = f"Dimensiones originales: {original_image.width}x{original_image.height}"
            
            # Obtener dimensiones según la resolución seleccionada
            selected_res = self.resolutions[self.selected_resolution.get()]
            
            if selected_res:  # Si no es "Original"
                # Calcular nueva resolución manteniendo proporción
                orig_ratio = original_image.width / original_image.height
                target_ratio = selected_res[0] / selected_res[1]
                
                if orig_ratio > target_ratio:
                    new_width = selected_res[0]
                    new_height = int(new_width / orig_ratio)
                else:
                    new_height = selected_res[1]
                    new_width = int(new_height * orig_ratio)
                
                # Redimensionar imagen
                resized_image = original_image.resize(
                    (new_width, new_height), 
                    Image.Resampling.LANCZOS
                )
            else:
                resized_image = original_image
                new_width = original_image.width
                new_height = original_image.height
            
            # Actualizar información de resolución con más detalles
            resolution_text = (
                f"{original_dimensions}\n"
                f"Resolución seleccionada: {self.selected_resolution.get()}\n"
                f"Dimensiones finales: {new_width}x{new_height}"
            )
            self.resolution_info.config(text=resolution_text)
            
            # Crear vista previa
            preview_width = 400
            ratio = preview_width / resized_image.width
            preview_height = int(resized_image.height * ratio)
            
            preview_image = resized_image.resize(
                (preview_width, preview_height), 
                Image.Resampling.LANCZOS
            )
            
            photo = ImageTk.PhotoImage(preview_image)
            self.preview_image = photo
            self.preview_label.config(image=photo)
            
            # Guardar la imagen redimensionada en una variable de la clase
            self.current_resized_image = resized_image
            
            # Habilitar todos los botones
            self.full_view_button.config(state='normal')
            self.save_image_button.config(state='normal')
            self.crop_button.config(state='normal')
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al procesar la imagen: {str(e)}")

    def on_resolution_change(self, event=None):
        """Actualiza la vista previa cuando se cambia la resolución"""
        if self.image_path:
            self.update_preview_image(self.image_path)

    def show_full_image(self):
        """Muestra la imagen en tamaño real en una nueva ventana"""
        if self.image_path:
            # Crear nueva ventana
            full_window = Toplevel(self.root)
            full_window.title("Vista Completa de la Imagen")
            
            try:
                # Cargar imagen con la resolución seleccionada
                original_image = Image.open(self.image_path)
                selected_res = self.resolutions[self.selected_resolution.get()]
                
                if selected_res:
                    # Aplicar redimensionamiento según la resolución seleccionada
                    orig_ratio = original_image.width / original_image.height
                    target_ratio = selected_res[0] / selected_res[1]
                    
                    if orig_ratio > target_ratio:
                        new_width = selected_res[0]
                        new_height = int(new_width / orig_ratio)
                    else:
                        new_height = selected_res[1]
                        new_width = int(new_height * orig_ratio)
                    
                    resized_image = original_image.resize(
                        (new_width, new_height), 
                        Image.Resampling.LANCZOS
                    )
                else:
                    resized_image = original_image
                
                # Guardar la imagen redimensionada en una variable de la clase
                self.current_resized_image = resized_image

                # Obtener dimensiones de la pantalla
                screen_width = self.root.winfo_screenwidth()
                screen_height = self.root.winfo_screenheight()
                
                # Calcular factor de escala si la imagen es más grande que la pantalla
                scale_width = screen_width / resized_image.width
                scale_height = screen_height / resized_image.height
                scale = min(scale_width, scale_height, 1.0) * 0.9  # 90% del tamaño máximo
                
                # Calcular nuevas dimensiones
                display_width = int(resized_image.width * scale)
                display_height = int(resized_image.height * scale)
                
                # Redimensionar para mostrar
                display_image = resized_image.resize(
                    (display_width, display_height),
                    Image.Resampling.LANCZOS
                )
                
                # Convertir a formato que tkinter puede mostrar
                photo = ImageTk.PhotoImage(display_image)
                
                # Crear canvas con barras de desplazamiento
                canvas = tk.Canvas(
                    full_window,
                    width=min(display_width, screen_width * 0.9),
                    height=min(display_height, screen_height * 0.9)
                )
                
                # Agregar barras de desplazamiento
                h_scroll = ttk.Scrollbar(full_window, orient='horizontal', command=canvas.xview)
                v_scroll = ttk.Scrollbar(full_window, orient='vertical', command=canvas.yview)
                
                # Configurar canvas
                canvas.configure(xscrollcommand=h_scroll.set, yscrollcommand=v_scroll.set)
                
                # Empaquetar elementos
                h_scroll.pack(side='bottom', fill='x')
                v_scroll.pack(side='right', fill='y')
                canvas.pack(side='left', fill='both', expand=True)
                
                # Mostrar imagen en canvas
                canvas.create_image(0, 0, image=photo, anchor='nw')
                canvas.image = photo  # Mantener referencia
                
                # Configurar región de desplazamiento
                canvas.configure(scrollregion=canvas.bbox('all'))
                
                # Agregar información de dimensiones
                info_label = tk.Label(
                    full_window,
                    text=f"Dimensiones: {display_width}x{display_height} pixels\n"
                         f"Resolución seleccionada: {self.selected_resolution.get()}",
                    pady=5
                )
                info_label.pack(side='bottom')
                
                # Centrar ventana
                full_window.update_idletasks()
                window_width = full_window.winfo_width()
                window_height = full_window.winfo_height()
                x = (screen_width - window_width) // 2
                y = (screen_height - window_height) // 2
                full_window.geometry(f"+{x}+{y}")
                
                # Frame para información y botones
                bottom_frame = tk.Frame(full_window)
                bottom_frame.pack(side='bottom', fill='x', padx=10, pady=5)

                # Información de dimensiones
                info_label = tk.Label(
                    bottom_frame,
                    text=f"Dimensiones: {display_width}x{display_height} pixels\n"
                         f"Resolución seleccionada: {self.selected_resolution.get()}",
                    pady=5
                )
                info_label.pack(side='left')

                # Botón para guardar imagen
                save_button = tk.Button(
                    bottom_frame,
                    text="Guardar Imagen Redimensionada",
                    command=lambda: self.save_resized_image(resized_image),
                    bg='#2196F3',
                    fg='white',
                    relief='flat',
                    padx=10
                )
                save_button.pack(side='right', padx=10)

            except Exception as e:
                messagebox.showerror("Error", f"Error al mostrar imagen completa: {str(e)}")
                full_window.destroy()

    def save_resized_image(self, image):
        """Guarda la imagen redimensionada"""
        try:
            # Obtener el nombre original del archivo
            original_filename = os.path.basename(self.image_path)
            filename_without_ext = os.path.splitext(original_filename)[0]
            selected_res = self.selected_resolution.get().replace(" ", "_")
            
            # Crear nombre por defecto
            default_filename = f"{filename_without_ext}_{selected_res}.png"
            
            # Abrir diálogo para guardar
            file_path = filedialog.asksaveasfilename(
                defaultextension=".png",
                initialfile=default_filename,
                filetypes=[
                    ("PNG files", "*.png"),
                    ("JPEG files", "*.jpg;*.jpeg"),
                    ("All files", "*.*")
                ]
            )
            
            if file_path:
                # Determinar el formato basado en la extensión
                file_ext = os.path.splitext(file_path)[1].lower()
                
                # Configurar parámetros de guardado según el formato
                save_params = {}
                if file_ext in ['.jpg', '.jpeg']:
                    save_params['quality'] = 95  # Alta calidad para JPEG
                elif file_ext == '.png':
                    save_params['optimize'] = True  # Optimizar PNG
                
                # Guardar la imagen
                image.save(file_path, **save_params)
                
                messagebox.showinfo(
                    "Éxito",
                    f"Imagen guardada exitosamente en:\n{file_path}"
                )
                
                # Preguntar si desea abrir la carpeta
                if messagebox.askyesno(
                    "Abrir carpeta",
                    "¿Deseas abrir la carpeta donde se guardó la imagen?"
                ):
                    folder_path = os.path.dirname(file_path)
                    os.startfile(folder_path)  # Windows
                    # Para otros sistemas operativos podrías usar:
                    # import subprocess
                    # subprocess.Popen(['xdg-open', folder_path])  # Linux
                    # subprocess.Popen(['open', folder_path])      # MacOS
                
        except Exception as e:
            messagebox.showerror(
                "Error",
                f"Error al guardar la imagen: {str(e)}"
            )

    def show_crop_window(self):
        """Muestra la ventana de recorte de imagen"""
        if not hasattr(self, 'current_resized_image'):
            messagebox.showerror("Error", "Por favor, carga una imagen primero")
            return

        # Crear nueva ventana
        self.crop_window = Toplevel(self.root)
        self.crop_window.title("Editar y Recortar Imagen")
        
        # Variables para el recorte
        self.crop_start_x = None
        self.crop_start_y = None
        self.crop_rect = None
        self.crop_feedback = None
        
        # Frame principal
        main_frame = tk.Frame(self.crop_window)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Frame para opciones de edición
        edit_frame = tk.LabelFrame(main_frame, text="Opciones de Edición", padx=10, pady=5)
        edit_frame.pack(fill='x', pady=(0, 10))
        
        # Frame para proporciones
        aspect_frame = tk.Frame(edit_frame)
        aspect_frame.pack(fill='x', pady=5)
        
        tk.Label(
            aspect_frame,
            text="Proporción:"
        ).pack(side='left')
        
        self.aspect_ratio = tk.StringVar(value="Libre")
        aspect_ratios = ["Libre", "16:9", "4:3", "1:1", "9:16", "3:4"]
        
        aspect_combo = ttk.Combobox(
            aspect_frame,
            textvariable=self.aspect_ratio,
            values=aspect_ratios,
            state='readonly',
            width=10
        )
        aspect_combo.pack(side='left', padx=5)
        aspect_combo.bind('<<ComboboxSelected>>', self.update_aspect_ratio)
        
        # Frame para rotación
        rotation_frame = tk.Frame(edit_frame)
        rotation_frame.pack(fill='x', pady=5)
        
        tk.Label(
            rotation_frame,
            text="Rotación:"
        ).pack(side='left')
        
        tk.Button(
            rotation_frame,
            text="↺ 90°",
            command=lambda: self.rotate_image(-90),
            bg='#2196F3',
            fg='white',
            relief='flat',
            width=5
        ).pack(side='left', padx=2)
        
        tk.Button(
            rotation_frame,
            text="↻ 90°",
            command=lambda: self.rotate_image(90),
            bg='#2196F3',
            fg='white',
            relief='flat',
            width=5
        ).pack(side='left', padx=2)
        
        tk.Button(
            rotation_frame,
            text="↻ 180°",
            command=lambda: self.rotate_image(180),
            bg='#2196F3',
            fg='white',
            relief='flat',
            width=5
        ).pack(side='left', padx=2)
        
        # Instrucciones
        instructions = tk.Label(
            main_frame,
            text="1. Ajusta la proporción o rotación si lo deseas\n"
                 "2. Haz clic y arrastra para seleccionar el área de recorte\n"
                 "3. Presiona 'Aplicar Recorte' cuando estés satisfecho",
            justify='left',
            pady=10
        )
        instructions.pack()

        # Canvas para la imagen
        self.crop_canvas = tk.Canvas(
            main_frame,
            cursor="cross"
        )
        self.crop_canvas.pack(fill='both', expand=True)
        
        # Frame para botones
        button_frame = tk.Frame(main_frame)
        button_frame.pack(pady=10)
        
        # Botones
        tk.Button(
            button_frame,
            text="Aplicar Recorte",
            command=self.apply_crop,
            bg='#4CAF50',
            fg='white'
        ).pack(side='left', padx=5)
        
        tk.Button(
            button_frame,
            text="Restablecer",
            command=self.reset_image,
            bg='#FF9800',
            fg='white'
        ).pack(side='left', padx=5)
        
        tk.Button(
            button_frame,
            text="Cancelar",
            command=self.crop_window.destroy,
            bg='#f44336',
            fg='white'
        ).pack(side='left', padx=5)
        
        # Preparar imagen para el canvas
        self.prepare_canvas_image()
        
        # Eventos del mouse
        self.crop_canvas.bind("<ButtonPress-1>", self.start_crop)
        self.crop_canvas.bind("<B1-Motion>", self.update_crop)
        self.crop_canvas.bind("<ButtonRelease-1>", self.end_crop)

    def prepare_canvas_image(self):
        """Prepara la imagen para mostrar en el canvas"""
        if hasattr(self, 'current_resized_image'):
            image = self.current_resized_image.copy()
        else:
            image = Image.open(self.image_path)
            
        # Redimensionar si es necesario
        display_size = (800, 600)  # Tamaño máximo de visualización
        image.thumbnail(display_size, Image.Resampling.LANCZOS)
        
        self.crop_photo = ImageTk.PhotoImage(image)
        self.crop_canvas.config(width=image.width, height=image.height)
        self.crop_canvas.create_image(0, 0, anchor='nw', image=self.crop_photo)

    def reset_image(self):
        """Restablece la imagen a su estado original"""
        self.current_resized_image = Image.open(self.image_path)
        self.prepare_canvas_image()
        if self.crop_rect:
            self.crop_canvas.delete(self.crop_rect)
            self.crop_rect = None

    def start_crop(self, event):
        """Inicia el recorte"""
        self.crop_start_x = event.x
        self.crop_start_y = event.y
        
        if self.crop_rect:
            self.crop_canvas.delete(self.crop_rect)
        if self.crop_feedback:
            self.crop_canvas.delete(self.crop_feedback)

    def update_crop(self, event):
        """Actualiza el área de recorte mientras se arrastra"""
        if self.crop_rect:
            self.crop_canvas.delete(self.crop_rect)
        if self.crop_feedback:
            self.crop_canvas.delete(self.crop_feedback)
        
        # Calcular dimensiones actuales
        width = abs(event.x - self.crop_start_x)
        height = abs(event.y - self.crop_start_y)
        
        # Si hay una proporción establecida, ajustar el rectángulo
        if self.current_aspect_ratio:
            # Determinar si ajustar altura o anchura
            if width / height > self.current_aspect_ratio:
                # Ajustar width basado en height
                width = height * self.current_aspect_ratio
            else:
                # Ajustar height basado en width
                height = width / self.current_aspect_ratio
        
        # Calcular coordenadas finales
        if event.x > self.crop_start_x:
            x1, x2 = self.crop_start_x, self.crop_start_x + width
        else:
            x1, x2 = self.crop_start_x - width, self.crop_start_x
            
        if event.y > self.crop_start_y:
            y1, y2 = self.crop_start_y, self.crop_start_y + height
        else:
            y1, y2 = self.crop_start_y - height, self.crop_start_y
        
        # Crear rectángulo de recorte
        self.crop_rect = self.crop_canvas.create_rectangle(
            x1, y1, x2, y2,
            outline='red',
            width=2
        )
        
        # Mostrar dimensiones
        self.crop_feedback = self.crop_canvas.create_text(
            x1 + 5, y1 + 5,
            text=f"{int(width)}x{int(height)}",
            fill='red',
            anchor='nw'
        )

    def end_crop(self, event):
        """Finaliza el recorte"""
        if self.crop_rect:
            # Obtener coordenadas finales
            bbox = self.crop_canvas.coords(self.crop_rect)
            width = abs(bbox[2] - bbox[0])
            height = abs(bbox[3] - bbox[1])
            
            # Actualizar feedback con dimensiones finales
            if self.crop_feedback:
                self.crop_canvas.delete(self.crop_feedback)
            self.crop_feedback = self.crop_canvas.create_text(
                bbox[0] + 5, bbox[1] + 5,
                text=f"Selección: {int(width)}x{int(height)}",
                fill='red',
                anchor='nw'
            )

    def apply_crop(self):
        """Aplica el recorte a la imagen"""
        if not self.crop_rect:
            messagebox.showwarning(
                "Advertencia",
                "Por favor, selecciona un área para recortar"
            )
            return
        
        try:
            # Obtener coordenadas del recorte
            bbox = self.crop_canvas.coords(self.crop_rect)
            x1, y1, x2, y2 = map(int, bbox)
            
            # Asegurar que las coordenadas estén en orden
            x1, x2 = min(x1, x2), max(x1, x2)
            y1, y2 = min(y1, y2), max(y1, y2)
            
            # Calcular factor de escala
            canvas_width = self.crop_canvas.winfo_width()
            canvas_height = self.crop_canvas.winfo_height()
            
            original_size = self.current_resized_image.size
            scale_x = original_size[0] / canvas_width
            scale_y = original_size[1] / canvas_height
            
            # Aplicar escala a las coordenadas
            x1, x2 = int(x1 * scale_x), int(x2 * scale_x)
            y1, y2 = int(y1 * scale_y), int(y2 * scale_y)
            
            # Recortar la imagen
            cropped_image = self.current_resized_image.crop((x1, y1, x2, y2))
            
            # Actualizar la imagen actual
            self.current_resized_image = cropped_image
            
            # Actualizar la vista previa
            self.update_preview_with_image(cropped_image)
            
            # Cerrar ventana de recorte
            self.crop_window.destroy()
            
            # Mostrar mensaje de éxito
            messagebox.showinfo("Éxito", "Imagen recortada exitosamente")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al recortar la imagen: {str(e)}")

    def update_preview_with_image(self, image):
        """Actualiza la vista previa con una imagen dada"""
        # Calcular dimensiones para la vista previa
        preview_width = 400
        ratio = preview_width / image.width
        preview_height = int(image.height * ratio)
        
        preview_image = image.resize(
            (preview_width, preview_height), 
            Image.Resampling.LANCZOS
        )
        
        photo = ImageTk.PhotoImage(preview_image)
        self.preview_image = photo
        self.preview_label.config(image=photo)
        self.update_create_button_state()

    def add_audio(self):
        """Agregar archivos de audio mejorado"""
        file_paths = filedialog.askopenfilenames(
            filetypes=[("Archivos de audio", "*.mp3 *.wav *.ogg *.m4a")]
        )
        
        for path in file_paths:
            try:
                audio = AudioFileClip(path)
                self.audio_clips.append({
                    'path': path,
                    'name': os.path.basename(path),
                    'duration': audio.duration
                })
                audio.close()
            except Exception as e:
                messagebox.showerror("Error", f"Error al cargar {path}: {str(e)}")
                
        self.update_audio_list()

    def remove_audio(self):
        """Eliminar audios seleccionados de la lista"""
        selected = self.audio_listbox.curselection()
        if not selected:
            return
            
        # Eliminar en orden inverso para mantener índices válidos
        for index in sorted(selected, reverse=True):
            # Restar duración
            self.total_duration -= self.audio_clips[index]['duration']
            # Eliminar de las listas
            self.audio_clips.pop(index)
            self.audio_listbox.delete(index)
            
        self.update_duration_label()

    def move_audio(self, direction):
        """Mover audio seleccionado arriba o abajo en la lista"""
        selected = self.audio_listbox.curselection()
        if not selected:
            return
            
        index = selected[0]
        new_index = index + direction
        
        if 0 <= new_index < self.audio_listbox.size():
            # Intercambiar en la lista de clips
            self.audio_clips[index], self.audio_clips[new_index] = \
                self.audio_clips[new_index], self.audio_clips[index]
            
            # Intercambiar en el listbox
            text = self.audio_listbox.get(index)
            self.audio_listbox.delete(index)
            self.audio_listbox.insert(new_index, text)
            self.audio_listbox.selection_clear(0, tk.END)
            self.audio_listbox.selection_set(new_index)

    def update_duration_label(self):
        """Actualizar etiqueta de duración total"""
        duration_str = str(datetime.timedelta(seconds=int(self.total_duration)))
        self.duration_label.config(text=f"Duración total: {duration_str}")

    def generate_waveform(self, audio_path):
        """Genera una forma de onda visual para el audio"""
        try:
            # Cargar audio con pydub
            audio = AudioSegment.from_file(audio_path)
            
            # Obtener datos de audio
            samples = np.array(audio.get_array_of_samples())
            
            # Crear imagen para la forma de onda
            width = self.waveform_canvas.winfo_width()
            height = 100
            
            if width <= 1:  # Si el canvas no está listo
                width = 400  # Valor por defecto
            
            # Crear imagen en blanco
            image = Image.new('RGB', (width, height), 'white')
            draw = ImageDraw.Draw(image)
            
            # Reducir muestras para ajustar al ancho5
            samples_per_pixel = len(samples) // width
            max_amplitude = max(abs(samples))
            
            # Dibujar forma de onda
            for x in range(width):
                if x * samples_per_pixel < len(samples):
                    chunk = samples[x * samples_per_pixel:(x + 1) * samples_per_pixel]
                    max_val = max(abs(chunk))
                    height_scaled = (max_val / max_amplitude) * (height / 2)
                    
                    # Dibujar línea vertical
                    y_center = height // 2
                    draw.line(
                        [x, y_center - height_scaled, x, y_center + height_scaled],
                        fill='#2196F3',
                        width=1
                    )
            
            # Convertir a PhotoImage
            self.waveform_image = ImageTk.PhotoImage(image)
            self.waveform_canvas.delete('all')
            self.waveform_canvas.create_image(
                0, 0,
                anchor='nw',
                image=self.waveform_image
            )
            
        except Exception as e:
            print(f"Error generando forma de onda: {e}")

    def on_audio_select(self, event):
        """Maneja la selección de un audio en la lista"""
        selected = self.audio_listbox.curselection()
        if selected:
            try:
                # Detener reproducción actual si existe
                self.stop_audio()
                
                # Habilitar botones
                self.play_button.config(state='normal')
                self.stop_button.config(state='normal')
                
                # Generar forma de onda
                audio_path = self.audio_clips[selected[0]]['path']
                self.generate_waveform(audio_path)
                
                # Actualizar etiqueta de tiempo
                total_time = self.audio_clips[selected[0]]['duration']
                total_str = str(datetime.timedelta(seconds=int(total_time)))
                self.time_label.config(text=f"00:00 / {total_str}")
                
            except Exception as e:
                messagebox.showerror("Error", f"Error al seleccionar audio: {str(e)}")
                self.play_button.config(state='disabled')
                self.stop_button.config(state='disabled')

    def play_selected_audio(self):
        """Reproduce el audio seleccionado"""
        selected = self.audio_listbox.curselection()
        if selected:
            try:
                # Detener reproducción actual si existe
                self.stop_audio()
                
                # Cargar y reproducir nuevo audio
                audio_path = self.audio_clips[selected[0]]['path']
                pygame.mixer.music.load(audio_path)
                pygame.mixer.music.play()
                
                # Actualizar botón
                self.play_button.config(
                    text="⏸ Pausar",
                    command=self.pause_audio
                )
                
                # Iniciar actualización de tiempo
                self.update_time_label()
                
            except Exception as e:
                messagebox.showerror("Error", f"Error reproduciendo audio: {str(e)}")

    def pause_audio(self):
        """Pausa la reproducción actual"""
        pygame.mixer.music.pause()
        self.play_button.config(
            text="▶ Reproducir",
            command=self.resume_audio
        )

    def resume_audio(self):
        """Reanuda la reproducción pausada"""
        pygame.mixer.music.unpause()
        self.play_button.config(
            text="⏸ Pausar",
            command=self.pause_audio
        )

    def stop_audio(self):
        """Detiene la reproducción actual"""
        pygame.mixer.music.stop()
        self.play_button.config(
            text="▶ Reproducir",
            command=self.play_selected_audio
        )
        self.time_label.config(text="00:00 / 00:00")

    def update_time_label(self):
        """Actualiza la etiqueta de tiempo durante la reproducción"""
        if pygame.mixer.music.get_busy():
            selected = self.audio_listbox.curselection()
            if selected:
                current_time = pygame.mixer.music.get_pos() / 1000  # en segundos
                total_time = self.audio_clips[selected[0]]['duration']
                
                current_str = str(datetime.timedelta(seconds=int(current_time)))
                total_str = str(datetime.timedelta(seconds=int(total_time)))
                
                self.time_label.config(text=f"{current_str} / {total_str}")
                
                # Actualizar cada 100ms
                self.root.after(100, self.update_time_label)

    def apply_aspect_ratio(self, event=None):
        """Aplica la proporción seleccionada a la imagen"""
        if not hasattr(self, 'current_resized_image'):
            return
            
        ratio = self.aspect_ratio.get()
        if ratio == "Original":
            # Restaurar imagen original
            self.update_preview_with_image(Image.open(self.image_path))
            return
            
        # Obtener dimensiones objetivo
        w, h = map(int, ratio.split(':'))
        target_ratio = w / h
        
        # Obtener imagen original
        img = Image.open(self.image_path)
        orig_ratio = img.width / img.height
        
        # Calcular nuevas dimensiones
        if orig_ratio > target_ratio:
            # Imagen más ancha que el objetivo
            new_height = img.height
            new_width = int(new_height * target_ratio)
        else:
            # Imagen más alta que el objetivo
            new_width = img.width
            new_height = int(new_width / target_ratio)
        
        # Crear imagen con fondo negro
        background = Image.new('RGB', (img.width, img.height), 'black')
        
        # Calcular posición para centrar
        left = (img.width - new_width) // 2
        top = (img.height - new_height) // 2
        
        # Redimensionar y pegar en el centro
        img_resized = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
        background.paste(img_resized, (left, top))
        
        # Actualizar imagen
        self.current_resized_image = background
        self.update_preview_with_image(background)
        
        # Mostrar dimensiones
        self.image_label.config(
            text=f"Imagen: {os.path.basename(self.image_path)}\n"
                 f"Dimensiones: {new_width}x{new_height} ({ratio})"
        )

    def rotate_image(self, degrees):
        """Rota la imagen los grados especificados"""
        if not hasattr(self, 'current_resized_image'):
            return
            
        try:
            # Obtener imagen actual
            if hasattr(self, 'current_resized_image'):
                img = self.current_resized_image
            else:
                img = Image.open(self.image_path)
            
            # Rotar imagen
            rotated = img.rotate(degrees, expand=True)
            
            # Actualizar imagen
            self.current_resized_image = rotated
            self.update_preview_with_image(rotated)
            
            # Actualizar dimensiones
            self.image_label.config(
                text=f"Imagen: {os.path.basename(self.image_path)}\n"
                     f"Dimensiones: {rotated.width}x{rotated.height}"
            )
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al rotar la imagen: {str(e)}")

    def update_aspect_ratio(self, event=None):
        """Actualiza la proporción de recorte actual"""
        ratio = self.aspect_ratio.get()
        if ratio == "Libre":
            self.current_aspect_ratio = None
        else:
            w, h = map(int, ratio.split(':'))
            self.current_aspect_ratio = w / h
        
        # Eliminar rectángulo de recorte existente
        if self.crop_rect:
            self.crop_canvas.delete(self.crop_rect)
            self.crop_rect = None

    def process_image(self, image_path, target_resolution=None):
        """Procesa la imagen para el video"""
        try:
            image = Image.open(image_path)
            
            if target_resolution:
                # Redimensionar manteniendo proporción
                target_width, target_height = target_resolution
                ratio = min(target_width/image.width, target_height/image.height)
                new_size = (int(image.width * ratio), int(image.height * ratio))
                image = image.resize(new_size, Image.Resampling.LANCZOS)
                
                # Crear fondo negro
                background = Image.new('RGB', target_resolution, 'black')
                # Centrar imagen
                offset = ((target_width - new_size[0]) // 2,
                         (target_height - new_size[1]) // 2)
                background.paste(image, offset)
                return background
            
            return image
            
        except Exception as e:
            messagebox.showerror("Error", f"Error procesando imagen: {str(e)}")
            return None

    def update_audio_list(self):
        """Actualiza la lista de audio y su duración total"""
        self.audio_listbox.delete(0, tk.END)
        self.total_duration = 0
        
        for clip in self.audio_clips:
            duration_str = str(datetime.timedelta(seconds=int(clip['duration'])))
            self.audio_listbox.insert(tk.END, f"{clip['name']} ({duration_str})")
            self.total_duration += clip['duration']
            
        self.update_duration_label()
        self.update_create_button_state()

if __name__ == "__main__":
    root = tk.Tk()
    app = VideoCreator(root)
    root.mainloop()