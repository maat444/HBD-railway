import os
from tkinter import *
from tkinter import ttk, filedialog, messagebox
from pydub import AudioSegment
from pydub.playback import play
import threading
import pygame
import time
from PIL import Image, ImageTk
import tempfile
import numpy as np
from scipy.signal import butter, filtfilt
import wave
import array

class AudioMixerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Mezclador de Audio Bilingüe")
        self.root.geometry("800x600")
        self.root.configure(bg='#f0f0f0')
        
        # Variables
        self.audio_ingles = None
        self.audio_espanol = None
        self.preview_thread = None
        self.is_playing = False
        self.audio_segment_ingles = None
        self.audio_segment_espanol = None
        
        # Inicializar pygame para reproducción
        pygame.mixer.init()
        
        # Agregar variable para el directorio temporal
        self.temp_dir = tempfile.gettempdir()
        
        # Agregar variables para el recorte
        self.trim_start_ingles = DoubleVar(value=0.0)
        self.trim_end_ingles = DoubleVar(value=0.0)
        self.trim_start_espanol = DoubleVar(value=0.0)
        self.trim_end_espanol = DoubleVar(value=0.0)
        self.duration_ingles = 0
        self.duration_espanol = 0
        
        # Agregar variables para procesamiento de audio
        self.noise_reduction = DoubleVar(value=0.0)
        self.high_boost = DoubleVar(value=0.0)
        self.clarity = DoubleVar(value=0.0)
        
        self.setup_ui()
    
    def setup_ui(self):
        # Frame principal
        main_frame = ttk.Frame(self.root)
        main_frame.pack(padx=20, pady=20, fill=BOTH, expand=True)
        
        # Sección de archivos
        files_frame = ttk.LabelFrame(main_frame, text="Selección de Archivos")
        files_frame.pack(fill=X, pady=10)
        
        # Audio Inglés
        ttk.Label(files_frame, text="Audio en Inglés:").grid(row=0, column=0, padx=5, pady=5)
        self.entry_ingles = ttk.Entry(files_frame, width=50)
        self.entry_ingles.grid(row=0, column=1, padx=5, pady=5)
        ttk.Button(files_frame, text="Seleccionar", command=lambda: self.seleccionar_archivo(self.entry_ingles, "ingles")).grid(row=0, column=2, padx=5, pady=5)
        
        # Audio Español
        ttk.Label(files_frame, text="Audio en Español:").grid(row=1, column=0, padx=5, pady=5)
        self.entry_espanol = ttk.Entry(files_frame, width=50)
        self.entry_espanol.grid(row=1, column=1, padx=5, pady=5)
        ttk.Button(files_frame, text="Seleccionar", command=lambda: self.seleccionar_archivo(self.entry_espanol, "espanol")).grid(row=1, column=2, padx=5, pady=5)
        
        # Control de volumen
        volume_frame = ttk.LabelFrame(main_frame, text="Control de Volumen")
        volume_frame.pack(fill=X, pady=10)
        
        # Volumen Inglés
        ttk.Label(volume_frame, text="Volumen Inglés:").grid(row=0, column=0, padx=5, pady=5)
        self.vol_ingles = ttk.Scale(volume_frame, from_=0, to=100, orient=HORIZONTAL)
        self.vol_ingles.set(100)
        self.vol_ingles.grid(row=0, column=1, padx=5, pady=5, sticky='ew')
        
        # Volumen Español
        ttk.Label(volume_frame, text="Volumen Español:").grid(row=1, column=0, padx=5, pady=5)
        self.vol_espanol = ttk.Scale(volume_frame, from_=0, to=100, orient=HORIZONTAL)
        self.vol_espanol.set(100)
        self.vol_espanol.grid(row=1, column=1, padx=5, pady=5, sticky='ew')
        
        # Frame para ajustes de duración
        trim_frame = ttk.LabelFrame(main_frame, text="Ajustes de Duración")
        trim_frame.pack(fill=X, pady=10)

        # Duración y ajustes para audio en inglés
        ttk.Label(trim_frame, text="Audio Inglés:").grid(row=0, column=0, padx=5, pady=5)
        self.duration_label_ingles = ttk.Label(trim_frame, text="Duración: 0:00")
        self.duration_label_ingles.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(trim_frame, text="Inicio (s):").grid(row=1, column=0, padx=5)
        self.trim_start_entry_ingles = ttk.Entry(trim_frame, width=10, 
            textvariable=self.trim_start_ingles)
        self.trim_start_entry_ingles.grid(row=1, column=1, padx=5)

        ttk.Label(trim_frame, text="Fin (s):").grid(row=1, column=2, padx=5)
        self.trim_end_entry_ingles = ttk.Entry(trim_frame, width=10,
            textvariable=self.trim_end_ingles)
        self.trim_end_entry_ingles.grid(row=1, column=3, padx=5)

        # Duración y ajustes para audio en español
        ttk.Label(trim_frame, text="Audio Español:").grid(row=2, column=0, padx=5, pady=5)
        self.duration_label_espanol = ttk.Label(trim_frame, text="Duración: 0:00")
        self.duration_label_espanol.grid(row=2, column=1, padx=5, pady=5)

        ttk.Label(trim_frame, text="Inicio (s):").grid(row=3, column=0, padx=5)
        self.trim_start_entry_espanol = ttk.Entry(trim_frame, width=10,
            textvariable=self.trim_start_espanol)
        self.trim_start_entry_espanol.grid(row=3, column=1, padx=5)

        ttk.Label(trim_frame, text="Fin (s):").grid(row=3, column=2, padx=5)
        self.trim_end_entry_espanol = ttk.Entry(trim_frame, width=10,
            textvariable=self.trim_end_espanol)
        self.trim_end_entry_espanol.grid(row=3, column=3, padx=5)

        # Botón para aplicar recortes
        ttk.Button(trim_frame, text="Aplicar Recortes", 
            command=self.aplicar_recortes).grid(row=4, column=0, columnspan=4, pady=10)

        # Frame para mejora de audio
        enhance_frame = ttk.LabelFrame(main_frame, text="Mejora de Audio")
        enhance_frame.pack(fill=X, pady=10)

        # Control de reducción de ruido
        ttk.Label(enhance_frame, text="Reducción de Ruido:").grid(row=0, column=0, padx=5, pady=5)
        ttk.Scale(enhance_frame, from_=0, to=100, orient=HORIZONTAL,
                 variable=self.noise_reduction).grid(row=0, column=1, padx=5, pady=5, sticky='ew')

        # Control de realce de agudos
        ttk.Label(enhance_frame, text="Realce de Agudos:").grid(row=1, column=0, padx=5, pady=5)
        ttk.Scale(enhance_frame, from_=0, to=100, orient=HORIZONTAL,
                 variable=self.high_boost).grid(row=1, column=1, padx=5, pady=5, sticky='ew')

        # Control de claridad
        ttk.Label(enhance_frame, text="Claridad:").grid(row=2, column=0, padx=5, pady=5)
        ttk.Scale(enhance_frame, from_=0, to=100, orient=HORIZONTAL,
                 variable=self.clarity).grid(row=2, column=1, padx=5, pady=5, sticky='ew')

        # Controles de reproducción
        control_frame = ttk.Frame(main_frame)
        control_frame.pack(pady=10)
        
        ttk.Button(control_frame, text="Vista Previa", command=self.preview_mix).pack(side=LEFT, padx=5)
        ttk.Button(control_frame, text="Detener", command=self.stop_preview).pack(side=LEFT, padx=5)
        ttk.Button(control_frame, text="Mezclar y Guardar", command=self.mezclar_audios).pack(side=LEFT, padx=5)
        
        # Barra de progreso
        self.progress_var = DoubleVar()
        self.progress_bar = ttk.Progressbar(main_frame, variable=self.progress_var, maximum=100)
        self.progress_bar.pack(fill=X, pady=10)
        
        # Etiqueta de estado
        self.status_label = ttk.Label(main_frame, text="Listo")
        self.status_label.pack(pady=5)

    def seleccionar_archivo(self, entry, tipo):
        file_path = filedialog.askopenfilename(filetypes=[("Audio files", "*.mp3 *.wav *.ogg")])
        if file_path:
            entry.delete(0, END)
            entry.insert(0, file_path)
            try:
                # Cargar el audio
                audio_segment = AudioSegment.from_file(file_path)
                duration = len(audio_segment) / 1000.0  # Convertir a segundos
                
                if tipo == "ingles":
                    self.audio_segment_ingles = audio_segment
                    self.duration_ingles = duration
                    self.duration_label_ingles.config(
                        text=f"Duración: {int(duration//60)}:{int(duration%60):02d}")
                    self.trim_end_ingles.set(duration)
                else:
                    self.audio_segment_espanol = audio_segment
                    self.duration_espanol = duration
                    self.duration_label_espanol.config(
                        text=f"Duración: {int(duration//60)}:{int(duration%60):02d}")
                    self.trim_end_espanol.set(duration)
            except Exception as e:
                messagebox.showerror("Error", f"Error al cargar el archivo: {str(e)}")

    def aplicar_recortes(self):
        try:
            if self.audio_segment_ingles:
                start_ms = int(self.trim_start_ingles.get() * 1000)
                end_ms = int(self.trim_end_ingles.get() * 1000)
                self.audio_segment_ingles = self.audio_segment_ingles[start_ms:end_ms]
            
            if self.audio_segment_espanol:
                start_ms = int(self.trim_start_espanol.get() * 1000)
                end_ms = int(self.trim_end_espanol.get() * 1000)
                self.audio_segment_espanol = self.audio_segment_espanol[start_ms:end_ms]
            
            messagebox.showinfo("Éxito", "Recortes aplicados correctamente")
        except Exception as e:
            messagebox.showerror("Error", f"Error al aplicar recortes: {str(e)}")

    def get_trimmed_audio(self, audio_segment, start_var, end_var):
        if audio_segment:
            start_ms = int(start_var.get() * 1000)
            end_ms = int(end_var.get() * 1000)
            return audio_segment[start_ms:end_ms]
        return None

    def apply_audio_enhancement(self, audio_segment):
        if audio_segment is None:
            return None

        # Convertir AudioSegment a numpy array de manera más eficiente
        samples = np.frombuffer(audio_segment.raw_data, dtype=np.int16)
        sample_rate = audio_segment.frame_rate

        # Procesar solo si es necesario
        if self.noise_reduction.get() > 0 or self.high_boost.get() > 0 or self.clarity.get() > 0:
            # Convertir a float32 para mejor precisión en el procesamiento
            samples = samples.astype(np.float32)
            
            # Aplicar mejoras solo si están activadas
            if self.noise_reduction.get() > 0:
                noise_factor = self.noise_reduction.get() / 200  # Reducido para ser más sutil
                samples = self.reduce_noise(samples, noise_factor)
            
            if self.high_boost.get() > 0:
                boost_factor = self.high_boost.get() / 200  # Reducido para ser más sutil
                samples = self.boost_high_frequencies(samples, sample_rate, boost_factor)
            
            if self.clarity.get() > 0:
                clarity_factor = self.clarity.get() / 200  # Reducido para ser más sutil
                samples = self.enhance_clarity(samples, sample_rate, clarity_factor)

            # Normalizar y convertir de vuelta a int16
            samples = np.clip(samples, -32768, 32767)
            samples = samples.astype(np.int16)

        # Crear nuevo AudioSegment de manera más eficiente
        enhanced_audio = AudioSegment(
            samples.tobytes(),
            frame_rate=sample_rate,
            sample_width=2,
            channels=audio_segment.channels
        )

        return enhanced_audio

    def reduce_noise(self, samples, factor):
        # Implementación mejorada de reducción de ruido usando filtrado espectral
        from scipy.signal import medfilt
        
        # Aplicar filtro de mediana para reducir ruido manteniendo la señal
        filtered = medfilt(samples, kernel_size=3)
        
        # Mezclar señal original con filtrada
        return samples * (1 - factor) + filtered * factor

    def boost_high_frequencies(self, samples, sample_rate, factor):
        # Implementación mejorada para realzar agudos
        nyquist = sample_rate / 2
        cutoff = 3000  # Frecuencia de corte ajustada
        
        # Usar orden más bajo para el filtro (más eficiente)
        b, a = butter(2, cutoff/nyquist, btype='high')
        high_freq = filtfilt(b, a, samples)
        
        # Mezcla más sutil
        return samples + (high_freq * factor)

    def enhance_clarity(self, samples, sample_rate, factor):
        # Implementación mejorada para claridad vocal
        nyquist = sample_rate / 2
        low_cutoff = 200   # Ajustado para voz
        high_cutoff = 5000 # Ajustado para voz
        
        # Usar orden más bajo para el filtro (más eficiente)
        b, a = butter(2, [low_cutoff/nyquist, high_cutoff/nyquist], btype='band')
        voice_band = filtfilt(b, a, samples)
        
        # Mezcla más sutil
        return samples + (voice_band * factor)

    def preview_mix(self):
        if not self.entry_ingles.get() or not self.entry_espanol.get():
            messagebox.showerror("Error", "Por favor, selecciona ambos archivos de audio.")
            return
            
        def preview_thread():
            self.is_playing = True
            self.status_label.config(text="Reproduciendo vista previa...")
            
            try:
                # Crear nombre de archivo temporal único
                temp_file = os.path.join(self.temp_dir, f"temp_preview_{time.time()}.mp3")
                
                # Obtener los volúmenes
                vol_ing = self.vol_ingles.get() / 100
                vol_esp = self.vol_espanol.get() / 100
                
                # Obtener audios recortados
                audio1 = self.get_trimmed_audio(
                    self.audio_segment_ingles, 
                    self.trim_start_ingles, 
                    self.trim_end_ingles
                )
                audio2 = self.get_trimmed_audio(
                    self.audio_segment_espanol,
                    self.trim_start_espanol,
                    self.trim_end_espanol
                )

                if not audio1 or not audio2:
                    raise Exception("Error al procesar los audios recortados")

                # Aplicar mejoras de audio
                if audio1:
                    audio1 = self.apply_audio_enhancement(audio1)
                if audio2:
                    audio2 = self.apply_audio_enhancement(audio2)

                # Aplicar volumen
                audio1 = audio1 - (20 * (1 - vol_ing))
                audio2 = audio2 - (20 * (1 - vol_esp))
                
                # Igualar duraciones
                max_length = max(len(audio1), len(audio2))
                if len(audio1) < max_length:
                    audio1 = audio1 + AudioSegment.silent(duration=max_length - len(audio1))
                if len(audio2) < max_length:
                    audio2 = audio2 + AudioSegment.silent(duration=max_length - len(audio2))
                
                # Mezclar
                mixed = audio1.overlay(audio2)
                
                # Exportar temporalmente para preview usando la ruta completa
                mixed.export(temp_file, format="mp3")
                
                # Reproducir
                pygame.mixer.music.load(temp_file)
                pygame.mixer.music.play()
                
                # Actualizar barra de progreso durante la reproducción
                while pygame.mixer.music.get_busy() and self.is_playing:
                    current_pos = pygame.mixer.music.get_pos() / 1000  # en segundos
                    progress = (current_pos / (len(mixed) / 1000)) * 100
                    self.progress_var.set(progress)
                    time.sleep(0.1)
                
                # Limpiar
                pygame.mixer.music.stop()
                if os.path.exists(temp_file):
                    try:
                        os.remove(temp_file)
                    except:
                        pass  # Ignorar errores al eliminar archivo temporal
                
            except Exception as e:
                self.status_label.config(text=f"Error en la vista previa: {str(e)}")
                messagebox.showerror("Error", f"Error durante la vista previa: {str(e)}")
            finally:
                self.is_playing = False
                self.status_label.config(text="Vista previa finalizada")
                self.progress_var.set(0)
        
        if self.is_playing:
            self.stop_preview()
        
        self.preview_thread = threading.Thread(target=preview_thread)
        self.preview_thread.start()

    def stop_preview(self):
        self.is_playing = False
        pygame.mixer.music.stop()
        self.status_label.config(text="Reproducción detenida")
        self.progress_var.set(0)

    def mezclar_audios(self):
        if not self.entry_ingles.get() or not self.entry_espanol.get():
            messagebox.showerror("Error", "Por favor, selecciona ambos archivos de audio.")
            return
        
        output_path = filedialog.asksaveasfilename(
            defaultextension=".mp3",
            filetypes=[("MP3 files", "*.mp3")]
        )
        
        if output_path:
            def mixing_thread():
                self.status_label.config(text="Mezclando audios...")
                
                try:
                    # Aplicar volúmenes
                    vol_ing = self.vol_ingles.get() / 100
                    vol_esp = self.vol_espanol.get() / 100
                    
                    audio1 = self.get_trimmed_audio(
                        self.audio_segment_ingles, 
                        self.trim_start_ingles, 
                        self.trim_end_ingles
                    )
                    audio2 = self.get_trimmed_audio(
                        self.audio_segment_espanol,
                        self.trim_start_espanol,
                        self.trim_end_espanol
                    )

                    if not audio1 or not audio2:
                        raise Exception("Error al procesar los audios recortados")

                    # Aplicar mejoras de audio
                    if audio1:
                        audio1 = self.apply_audio_enhancement(audio1)
                    if audio2:
                        audio2 = self.apply_audio_enhancement(audio2)

                    # Aplicar volumen
                    audio1 = audio1 - (20 * (1 - vol_ing))
                    audio2 = audio2 - (20 * (1 - vol_esp))
                    
                    # Igualar duraciones
                    max_length = max(len(audio1), len(audio2))
                    if len(audio1) < max_length:
                        audio1 = audio1 + AudioSegment.silent(duration=max_length - len(audio1))
                    if len(audio2) < max_length:
                        audio2 = audio2 + AudioSegment.silent(duration=max_length - len(audio2))
                    
                    # Mezclar
                    mixed = audio1.overlay(audio2)
                    
                    # Exportar
                    self.progress_var.set(50)
                    mixed.export(output_path, format="mp3", bitrate="320k")
                    self.progress_var.set(100)
                    
                    self.status_label.config(text="¡Mezcla completada!")
                    messagebox.showinfo("Éxito", f"Archivo mezclado guardado en:\n{output_path}")
                    
                except Exception as e:
                    messagebox.showerror("Error", f"Error durante la mezcla: {str(e)}")
                    self.status_label.config(text="Error durante la mezcla")
                
                finally:
                    self.progress_var.set(0)
            
            thread = threading.Thread(target=mixing_thread)
            thread.start()

if __name__ == "__main__":
    root = Tk()
    app = AudioMixerApp(root)
    root.mainloop()