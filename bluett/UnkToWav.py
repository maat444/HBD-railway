import os
import threading
from tkinter import Tk, Button, Label, Entry, filedialog, messagebox, StringVar
from tkinter import ttk
from pydub import AudioSegment
from pydub.exceptions import CouldntDecodeError

class AudioConverterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Conversor de Audio Universal")
        self.root.geometry("500x450")
        self.root.configure(bg="#f0f0f0")
        
        self.input_formats = [
            ("Archivos de Audio", "*.mp3;*.wav;*.ogg;*.flac;*.m4a;*.aac;*.wma;*.aiff;*.unknown"),
            ("Todos los archivos", "*.*")
        ]
        self.output_formats = {
            "WAV": ".wav",
            "MP3": ".mp3",
            "OGG": ".ogg",
            "FLAC": ".flac",
            "M4A": ".m4a",
            "AAC": ".aac",
            "WMA": ".wma",
            "AIFF": ".aiff"
        }
        
        self.input_file = None
        self.output_folder = StringVar()
        self.conversion_status = StringVar(value="Esperando archivo...")
        self.output_format = StringVar(value="WAV")
        self.is_converting = False
        
        self.create_widgets()
        
    def create_widgets(self):
        # Frame principal
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill='both', expand=True)
        
        # Sección de archivo de entrada
        input_frame = ttk.LabelFrame(main_frame, text="Archivo de Entrada", padding="5")
        input_frame.pack(fill='x', pady=5)
        
        self.input_entry = Entry(input_frame, width=50, state='readonly')
        self.input_entry.pack(side='left', padx=5, expand=True, fill='x')
        
        ttk.Button(input_frame, text="Buscar", command=self.select_input_file).pack(side='right')
        
        # Sección de carpeta de salida
        output_frame = ttk.LabelFrame(main_frame, text="Carpeta de Destino", padding="5")
        output_frame.pack(fill='x', pady=5)
        
        self.output_entry = Entry(output_frame, textvariable=self.output_folder, state='readonly', width=50)
        self.output_entry.pack(side='left', padx=5, expand=True, fill='x')
        
        ttk.Button(output_frame, text="Buscar", command=self.select_output_folder).pack(side='right')
        
        # Sección de formato de salida
        format_frame = ttk.LabelFrame(main_frame, text="Formato de Salida", padding="5")
        format_frame.pack(fill='x', pady=5)
        
        format_combo = ttk.Combobox(format_frame, textvariable=self.output_format,
                                  values=list(self.output_formats.keys()),
                                  state='readonly')
        format_combo.pack(pady=5)
        
        # Sección de estado y progreso
        status_frame = ttk.LabelFrame(main_frame, text="Estado", padding="5")
        status_frame.pack(fill='x', pady=5)
        
        ttk.Label(status_frame, textvariable=self.conversion_status).pack(pady=5)
        
        self.progress_bar = ttk.Progressbar(status_frame, length=300, mode='indeterminate')
        self.progress_bar.pack(pady=5, fill='x')
        
        # Botón de conversión
        self.convert_button = ttk.Button(main_frame, text="Convertir",
                                       command=self.start_conversion)
        self.convert_button.pack(pady=20)
        
    def select_input_file(self):
        self.input_file = filedialog.askopenfilename(filetypes=self.input_formats)
        self.input_entry.config(state='normal')
        self.input_entry.delete(0, 'end')
        self.input_entry.insert(0, self.input_file)
        self.input_entry.config(state='readonly')
        self.conversion_status.set("Archivo seleccionado")
        
    def select_output_folder(self):
        folder = filedialog.askdirectory()
        self.output_folder.set(folder)
        
    def start_conversion(self):
        if self.is_converting:
            return
            
        if not self.input_file:
            messagebox.showerror("Error", "Por favor, selecciona un archivo de entrada.")
            return
            
        if not self.output_folder.get():
            messagebox.showerror("Error", "Por favor, selecciona una carpeta de destino.")
            return
            
        self.is_converting = True
        self.convert_button.config(state='disabled')
        self.progress_bar.start(10)
        self.conversion_status.set("Convirtiendo...")
        
        # Iniciar la conversión en un hilo separado
        conversion_thread = threading.Thread(target=self.convert_to_wav)
        conversion_thread.daemon = True
        conversion_thread.start()
        
    def convert_to_wav(self):
        try:
            # Cargar el archivo de audio
            audio = AudioSegment.from_file(self.input_file)
            
            # Obtener el nombre del archivo sin la extensión
            base_name = os.path.basename(self.input_file)
            file_name = os.path.splitext(base_name)[0]
            
            # Obtener la extensión del formato seleccionado
            output_ext = self.output_formats[self.output_format.get()]
            
            # Crear la ruta de salida
            output_path = os.path.join(self.output_folder.get(), f"{file_name}{output_ext}")
            
            # Exportar el archivo al formato seleccionado
            audio.export(output_path, format=output_ext[1:])
            
            # Actualizar la interfaz en el hilo principal
            self.root.after(0, self.conversion_completed, output_path)
            
        except CouldntDecodeError:
            self.root.after(0, self.show_error, 
                          "No se pudo decodificar el archivo. Asegúrate de que es un archivo de audio válido.")
        except Exception as e:
            self.root.after(0, self.show_error, f"Ocurrió un error inesperado: {e}")
            
    def conversion_completed(self, output_path):
        self.progress_bar.stop()
        self.is_converting = False
        self.convert_button.config(state='normal')
        self.conversion_status.set("Conversión completada")
        messagebox.showinfo("Éxito", f"El archivo se ha convertido y guardado en:\n{output_path}")
        
    def show_error(self, message):
        self.progress_bar.stop()
        self.is_converting = False
        self.convert_button.config(state='normal')
        self.conversion_status.set("Error en la conversión")
        messagebox.showerror("Error", message)

if __name__ == "__main__":
    root = Tk()
    app = AudioConverterApp(root)
    root.mainloop()