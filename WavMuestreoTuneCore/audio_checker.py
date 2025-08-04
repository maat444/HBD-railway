import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import soundfile as sf
import os
import numpy as np
import psutil
import gc
import threading
from queue import Queue, Empty
import resampy  # Mejor calidad de remuestreo
from scipy import signal
from pydub import AudioSegment  # Añadir esta importación
from concurrent.futures import ThreadPoolExecutor
import math

class AudioCheckerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Conversor de Audio")
        self.root.geometry("500x500")
        self.output_dir = None
        self.queue = Queue()
        self.processing = False
        self.specs_label = None  # Añadir nueva variable
        self.target_specs = tk.StringVar(value="high")  # Variable para las especificaciones objetivo
        self.create_widgets()
        self.check_queue()

    def create_widgets(self):
        # Botón para seleccionar archivo
        self.select_button = tk.Button(
            self.root,
            text="Seleccionar archivo (WAV/MP3)",
            command=self.select_file
        )
        self.select_button.pack(pady=20)

        # Etiqueta para mostrar el archivo seleccionado
        self.file_label = tk.Label(self.root, text="Ningún archivo seleccionado")
        self.file_label.pack(pady=10)

        # Frame para selección de carpeta de destino
        self.output_frame = ttk.LabelFrame(self.root, text="Carpeta de destino")
        self.output_frame.pack(pady=10, padx=10, fill="x")

        # Etiqueta para mostrar la carpeta de destino
        self.output_label = tk.Label(
            self.output_frame, 
            text="No se ha seleccionado carpeta de destino",
            wraplength=350
        )
        self.output_label.pack(pady=5)

        # Botón para seleccionar carpeta de destino
        self.output_button = tk.Button(
            self.output_frame,
            text="Seleccionar carpeta de destino",
            command=self.select_output_dir
        )
        self.output_button.pack(pady=5)

        # Frame para opciones de conversión de formato
        self.conversion_frame = ttk.LabelFrame(self.root, text="Conversión de formato")
        self.conversion_frame.pack(pady=10, padx=10, fill="x")

        # Selector del formato de salida
        self.format_var = tk.StringVar(value="wav")
        ttk.Radiobutton(self.conversion_frame, text="Convertir a WAV", 
                       variable=self.format_var, value="wav").pack(pady=5)
        ttk.Radiobutton(self.conversion_frame, text="Convertir a MP3", 
                       variable=self.format_var, value="mp3").pack(pady=5)

        # Botón para convertir formato
        self.convert_button = tk.Button(
            self.conversion_frame,
            text="Convertir Formato",
            command=self.convert_format,
            state='disabled'
        )
        self.convert_button.pack(pady=10)

        # Frame para verificación de especificaciones
        self.specs_frame = ttk.LabelFrame(self.root, text="Verificación de especificaciones")
        self.specs_frame.pack(pady=10, padx=10, fill="x")

        # Añadir opciones de especificaciones
        specs_options_frame = ttk.Frame(self.specs_frame)
        specs_options_frame.pack(pady=5, fill="x")
        
        ttk.Radiobutton(
            specs_options_frame,
            text="Alta calidad (24 bits/192kHz)",
            variable=self.target_specs,
            value="high"
        ).pack(pady=2)
        
        ttk.Radiobutton(
            specs_options_frame,
            text="Calidad estándar (16 bits/44.1kHz)",
            variable=self.target_specs,
            value="standard"
        ).pack(pady=2)

        # Botón para verificar/convertir especificaciones
        self.check_specs_button = tk.Button(
            self.specs_frame,
            text="Verificar/Convertir especificaciones",
            command=self.check_and_convert_specs,
            state='disabled'
        )
        self.check_specs_button.pack(pady=5)

        # Añadir etiqueta para mostrar especificaciones dentro del specs_frame
        self.specs_label = tk.Label(
            self.specs_frame,
            text="",
            wraplength=350,
            justify=tk.LEFT
        )
        self.specs_label.pack(pady=5)

        # Añadir barra de progreso
        self.progress_frame = ttk.LabelFrame(self.root, text="Progreso")
        self.progress_frame.pack(pady=10, padx=10, fill="x")
        
        self.progress_bar = ttk.Progressbar(
            self.progress_frame,
            orient="horizontal",
            length=300,
            mode="determinate"
        )
        self.progress_bar.pack(pady=10, padx=10)
        
        self.progress_label = tk.Label(self.progress_frame, text="")
        self.progress_label.pack(pady=5)

    def select_file(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("Archivos de audio", "*.wav *.mp3")]
        )
        if file_path:
            self.file_path = file_path
            self.file_label.config(text=os.path.basename(file_path))
            self.convert_button.config(state='normal')
            
            # Mostrar especificaciones para archivos WAV
            if file_path.lower().endswith('.wav'):
                self.check_specs_button.config(state='normal')
                try:
                    with sf.SoundFile(file_path) as f:
                        sample_bits = f.subtype
                        sample_rate = f.samplerate
                        channels = f.channels
                        specs_text = (
                            f"Especificaciones actuales:\n"
                            f"• Tamaño de muestra: {sample_bits}\n"
                            f"• Frecuencia de muestreo: {sample_rate} Hz\n"
                            f"• Canales: {channels}"
                        )
                        # Verificar si cumple con alguna de las especificaciones objetivo
                        is_high_quality = (sample_rate == 192000 and sample_bits == 'PCM_24')
                        is_standard_quality = (sample_rate == 44100 and sample_bits == 'PCM_16')
                        
                        if is_high_quality or is_standard_quality:
                            color = "blue"
                            specs_text += "\n(Cumple con las especificaciones)"
                        else:
                            color = "black"
                        
                        self.specs_label.config(text=specs_text, fg=color)
                except Exception as e:
                    self.specs_label.config(
                        text=f"Error al leer especificaciones: {str(e)}",
                        fg="red"
                    )
            else:
                self.check_specs_button.config(state='disabled')
                self.specs_label.config(
                    text="Formato MP3 detectado.\nConvierta a WAV para ver/modificar especificaciones.",
                    fg="gray"
                )
            
            # Establecer formato de salida opuesto al formato de entrada
            current_ext = os.path.splitext(file_path)[1].lower()
            self.format_var.set('mp3' if current_ext == '.wav' else 'wav')

    def select_output_dir(self):
        dir_path = filedialog.askdirectory(title="Seleccionar carpeta de destino")
        if dir_path:
            self.output_dir = dir_path
            self.output_label.config(text=f"Carpeta: {dir_path}")

    def convert_format(self):
        """Convertir formato en un hilo separado"""
        if self.processing:
            messagebox.showwarning("Advertencia", "Ya hay una conversión en proceso")
            return

        if not self.output_dir:
            messagebox.showwarning("Advertencia", "Seleccione una carpeta de destino primero")
            return

        def process_format_conversion():
            try:
                self.update_progress(0, "Iniciando conversión de formato...")
                input_ext = os.path.splitext(self.file_path)[1].lower()
                output_format = self.format_var.get()
                
                if input_ext[1:] == output_format:
                    self.queue.put(("success", "El archivo ya está en el formato seleccionado."))
                    return

                base_name = os.path.basename(os.path.splitext(self.file_path)[0])
                new_file = os.path.join(self.output_dir, f"{base_name}_converted.{output_format}")

                self.update_progress(30, "Convirtiendo...")
                if output_format == 'wav':
                    audio = AudioSegment.from_mp3(self.file_path)
                    audio.export(new_file, format="wav")
                else:
                    audio = AudioSegment.from_wav(self.file_path)
                    audio.export(new_file, format="mp3", bitrate="320k")

                self.update_progress(100, "¡Conversión completada!")
                self.queue.put(("success", f"Archivo convertido guardado como:\n{os.path.basename(new_file)}"))

            except Exception as e:
                self.queue.put(("error", f"Error al convertir el formato: {str(e)}"))
            finally:
                self.processing = False
                self.update_progress(0, "")

        self.processing = True
        thread = threading.Thread(target=process_format_conversion)
        thread.daemon = True
        thread.start()

    def check_system_resources(self):
        """Verificar si hay suficiente memoria disponible"""
        available_memory = psutil.virtual_memory().available
        required_memory = os.path.getsize(self.file_path) * 2  # Estimación aproximada
        return available_memory > required_memory

    def update_progress(self, value, message):
        """Actualizar barra de progreso y mensaje"""
        print(f"Enviando actualización: {value}% - {message}")  # Debug
        self.queue.put(("progress", (value, message)))
        self.root.update_idletasks()

    def check_queue(self):
        """Revisar mensajes de la cola para actualizar la UI"""
        try:
            msg = self.queue.get_nowait()
            if isinstance(msg, tuple):
                command, data = msg
                if command == "progress":
                    value, text = data
                    print(f"Actualizando barra de progreso: {value}% - {text}")  # Debug
                    self.progress_bar["value"] = value
                    self.progress_label.config(text=text)
                    self.root.update()
                elif command == "error":
                    messagebox.showerror("Error", data)
                    self.processing = False
                elif command == "success":
                    messagebox.showinfo("Éxito", data)
                    self.processing = False
        except Empty:
            pass
        finally:
            # Actualizar más frecuentemente mientras se procesa
            delay = 10 if self.processing else 100
            self.root.after(delay, self.check_queue)

    def process_audio(self):
        """Procesar el audio en un hilo separado"""
        try:
            print("\n=== Iniciando proceso de conversión ===")
            
            if not self.check_system_resources():
                print("Error: Memoria insuficiente")
                self.queue.put(("error", "No hay suficiente memoria disponible"))
                return

            self.update_progress(10, "Analizando archivo...")
            print(f"Analizando archivo: {self.file_path}")
            
            # Determinar especificaciones objetivo
            target_specs = self.target_specs.get()
            target_sr = 192000 if target_specs == "high" else 44100
            target_bits = 'PCM_24' if target_specs == "high" else 'PCM_16'
            
            # Leer el archivo de audio una sola vez
            with sf.SoundFile(self.file_path) as f:
                sample_bits = f.subtype
                sample_rate = f.samplerate
                total_frames = len(f)
                channels = f.channels
                
                print(f"\nInformación del archivo original:")
                print(f"- Bits de muestra: {sample_bits}")
                print(f"- Frecuencia de muestreo: {sample_rate} Hz")
                print(f"- Frames totales: {total_frames}")
                print(f"- Canales: {channels}")

                if sample_rate == target_sr and sample_bits == target_bits:
                    self.queue.put(("success", f"El archivo ya cumple con las especificaciones:\n{target_bits}, {target_sr}Hz"))
                    return

                self.update_progress(20, "Leyendo archivo...")
                audio_data = f.read()
                print(f"Datos leídos: {audio_data.shape}")

            self.update_progress(40, "Iniciando procesamiento...")

            # Modificar la estrategia de procesamiento para alta calidad
            if target_specs == "high":
                # Dividir el audio en segmentos más pequeños para procesar
                segment_duration = 30  # segundos por segmento
                segment_samples = int(sample_rate * segment_duration)
                total_segments = math.ceil(len(audio_data) / segment_samples)
                
                resampled_segments = []
                
                def process_segment(segment_data, segment_num):
                    try:
                        # Procesar canales del segmento
                        segment_channels = []
                        for ch in range(channels):
                            channel_data = segment_data[:, ch] if channels > 1 else segment_data
                            resampled = resampy.resample(
                                channel_data,
                                sample_rate,
                                target_sr,
                                filter='kaiser_fast'  # Usar filtro más rápido
                            )
                            segment_channels.append(resampled)
                        
                        # Combinar canales del segmento
                        segment_result = np.stack(segment_channels, axis=-1) if channels > 1 else segment_channels[0]
                        progress = 50 + (segment_num + 1) * 25 // total_segments
                        self.update_progress(progress, f"Procesando segmento {segment_num + 1} de {total_segments}...")
                        return segment_result
                    except Exception as e:
                        print(f"Error en segmento {segment_num}: {str(e)}")
                        return None

                # Procesar segmentos
                self.update_progress(50, "Iniciando procesamiento por segmentos...")
                with ThreadPoolExecutor(max_workers=2) as executor:
                    futures = []
                    for i in range(total_segments):
                        start_idx = i * segment_samples
                        end_idx = min(start_idx + segment_samples, len(audio_data))
                        segment = audio_data[start_idx:end_idx]
                        futures.append(executor.submit(process_segment, segment, i))
                    
                    # Recolectar resultados
                    for future in futures:
                        result = future.result()
                        if result is not None:
                            resampled_segments.append(result)
                
                # Combinar todos los segmentos
                self.update_progress(75, "Combinando segmentos...")
                audio_resampled = np.concatenate(resampled_segments, axis=0)
                
            else:
                # Proceso original para calidad estándar
                if sample_rate != target_sr:
                    print(f"\nRemuestreando de {sample_rate}Hz a {target_sr}Hz")
                    self.update_progress(50, "Realizando remuestreo...")
                    
                    try:
                        # Procesar cada canal por separado con manejo de progreso
                        resampled_channels = []
                        for ch in range(channels):
                            self.update_progress(
                                50 + (ch + 1) * 20 // channels,
                                f"Procesando canal {ch + 1} de {channels}..."
                            )
                            
                            channel_data = audio_data[:, ch] if channels > 1 else audio_data
                            resampled = resampy.resample(
                                channel_data,
                                sample_rate,
                                target_sr,
                                filter='kaiser_best'
                            )
                            resampled_channels.append(resampled)
                            
                            # Liberar memoria del canal procesado
                            del channel_data
                            gc.collect()

                        # Reconstruir el audio multicanal
                        self.update_progress(75, "Combinando canales...")
                        audio_resampled = np.stack(resampled_channels, axis=-1) if channels > 1 else resampled_channels[0]
                        print(f"Remuestreo completado. Nueva forma: {audio_resampled.shape}")
                        
                        # Liberar memoria de los canales individuales
                        del resampled_channels
                        gc.collect()
                    except Exception as e:
                        print(f"Error durante el remuestreo: {str(e)}")
                        raise
                else:
                    audio_resampled = audio_data
                    print("No se requiere remuestreo")
                    self.update_progress(75, "Preparando formato final...")

            # Liberar memoria del audio original
            del audio_data
            gc.collect()

            self.update_progress(85, "Normalizando audio...")
            # Normalizar el audio para evitar clipping
            max_val = np.max(np.abs(audio_resampled))
            if max_val > 0:
                audio_resampled = audio_resampled / max_val * 0.99

            # Preparar para guardar
            self.update_progress(90, "Guardando archivo...")
            base_name = os.path.basename(os.path.splitext(self.file_path)[0])
            specs_str = "192k_24bit" if target_specs == "high" else "44k_16bit"
            new_file = os.path.join(self.output_dir, f"{base_name}_{specs_str}.wav")
            
            try:
                # Guardar con las nuevas especificaciones
                sf.write(
                    new_file,
                    audio_resampled,
                    target_sr,
                    subtype=target_bits,
                    format='WAV'
                )
            except Exception as e:
                print(f"Error al guardar el archivo: {str(e)}")
                raise

            self.update_progress(95, "Verificando archivo...")
            # Verificar el archivo resultante
            with sf.SoundFile(new_file) as f:
                print("\nVerificando archivo convertido:")
                print(f"- Nuevo bits de muestra: {f.subtype}")
                print(f"- Nueva frecuencia: {f.samplerate} Hz")
                print(f"- Nuevos frames: {len(f)}")
                print(f"- Nuevos canales: {f.channels}")

            # Limpiar memoria final
            del audio_resampled
            gc.collect()

            self.update_progress(100, "¡Conversión completada!")
            self.queue.put(("success", f"Archivo convertido guardado en:\n{new_file}"))
            print("\n=== Proceso completado exitosamente ===")

        except Exception as e:
            print(f"\nERROR: {str(e)}")
            import traceback
            print("Stacktrace:", traceback.format_exc())
            self.queue.put(("error", f"Error durante la conversión: {str(e)}"))
        finally:
            self.processing = False
            self.update_progress(0, "")

    def check_and_convert_specs(self):
        """Iniciar conversión en un hilo separado"""
        if self.processing:
            messagebox.showwarning("Advertencia", "Ya hay una conversión en proceso")
            return

        if not self.output_dir:
            messagebox.showwarning("Advertencia", "Seleccione una carpeta de destino primero")
            return

        target_specs = "24 bits/192kHz" if self.target_specs.get() == "high" else "16 bits/44.1kHz"
        response = messagebox.askyesno(
            "Confirmar conversión",
            f"¿Desea convertir el archivo a {target_specs}?"
        )
        
        if response:
            self.processing = True
            thread = threading.Thread(target=self.process_audio)
            thread.daemon = True
            thread.start()

if __name__ == "__main__":
    root = tk.Tk()
    app = AudioCheckerApp(root)
    root.mainloop()
