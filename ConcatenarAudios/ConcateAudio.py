import tkinter as tk
from tkinter import filedialog, messagebox
from pydub import AudioSegment
import os

class AudioMergerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Unificador de Audio")
        self.root.geometry("400x300")
        
        # Variables para almacenar las rutas de los archivos
        self.audio1_path = None
        self.audio2_path = None
        
        # Crear elementos de la interfaz
        self.label = tk.Label(root, text="Unificador de Archivos de Audio", font=("Arial", 14))
        self.label.pack(pady=10)
        
        # Botones para cargar audios
        self.btn_audio1 = tk.Button(root, text="Cargar Audio 1", command=self.load_audio1)
        self.btn_audio1.pack(pady=5)
        
        self.audio1_status = tk.Label(root, text="No seleccionado")
        self.audio1_status.pack()
        
        self.btn_audio2 = tk.Button(root, text="Cargar Audio 2", command=self.load_audio2)
        self.btn_audio2.pack(pady=5)
        
        self.audio2_status = tk.Label(root, text="No seleccionado")
        self.audio2_status.pack()
        
        # Botón de unir (inicialmente deshabilitado)
        self.btn_merge = tk.Button(root, text="Unir y Guardar", 
                                 command=self.merge_audio, 
                                 state="disabled")
        self.btn_merge.pack(pady=20)
        
    def load_audio1(self):
        try:
            file_path = filedialog.askopenfilename(
                filetypes=[("Archivos de audio", "*.mp3 *.wav *.ogg")]
            )
            if file_path:
                self.audio1_path = file_path
                self.audio1_status.config(text=f"Seleccionado: {os.path.basename(file_path)}")
                messagebox.showinfo("Éxito", "Audio 1 cargado correctamente")
                self.check_merge_button()
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar Audio 1: {str(e)}")
            
    def load_audio2(self):
        try:
            file_path = filedialog.askopenfilename(
                filetypes=[("Archivos de audio", "*.mp3 *.wav *.ogg")]
            )
            if file_path:
                self.audio2_path = file_path
                self.audio2_status.config(text=f"Seleccionado: {os.path.basename(file_path)}")
                messagebox.showinfo("Éxito", "Audio 2 cargado correctamente")
                self.check_merge_button()
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar Audio 2: {str(e)}")
    
    def check_merge_button(self):
        # Habilitar el botón de unir solo si ambos audios están cargados
        if self.audio1_path and self.audio2_path:
            self.btn_merge.config(state="normal")
    
    def merge_audio(self):
        if not self.audio1_path or not self.audio2_path:
            messagebox.showwarning("Advertencia", "Por favor carga ambos archivos de audio")
            return
        
        try:
            # Cargar los archivos de audio
            audio1 = AudioSegment.from_file(self.audio1_path)
            audio2 = AudioSegment.from_file(self.audio2_path)
            
            # Unir los audios
            merged_audio = audio1 + audio2
            
            # Pedir directorio de salida
            output_dir = filedialog.askdirectory(title="Selecciona carpeta de salida")
            if not output_dir:
                return
                
            # Generar nombre de archivo único
            output_file = os.path.join(output_dir, "audio_unido.mp3")
            
            # Exportar el archivo unido
            merged_audio.export(output_file, format="mp3")
            
            messagebox.showinfo("Éxito", f"Archivos unidos exitosamente!\nGuardado en: {output_file}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al unir los audios: {str(e)}")

def main():
    try:
        root = tk.Tk()
        app = AudioMergerApp(root)
        root.mainloop()
    except Exception as e:
        messagebox.showerror("Error Fatal", f"Error en la aplicación: {str(e)}")

if __name__ == "__main__":
    main()