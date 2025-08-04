import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
from PIL import Image
import easyocr
import os

class OCRApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Extractor de Texto de Imágenes")
        self.root.geometry("700x550")
        
        # Variables
        self.input_path = tk.StringVar()
        self.output_dir = tk.StringVar()
        self.language = tk.StringVar(value='es')  # Cambiado a código ISO 639-1
        # Inicializar el lector de OCR
        self.reader = None
        
        # Crear widgets
        self.create_widgets()
        
    def create_widgets(self):
        # Marco principal
        main_frame = tk.Frame(self.root, padx=10, pady=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Selección de archivo de entrada
        input_frame = tk.Frame(main_frame)
        input_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(input_frame, text="Imagen de Entrada:").grid(row=0, column=0, sticky='w')
        tk.Entry(input_frame, textvariable=self.input_path, width=50).grid(row=0, column=1, padx=5)
        tk.Button(input_frame, text="Examinar...", command=self.browse_input).grid(row=0, column=2)
        
        # Selección de carpeta de destino
        output_frame = tk.Frame(main_frame)
        output_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(output_frame, text="Carpeta Destino:").grid(row=0, column=0, sticky='w')
        tk.Entry(output_frame, textvariable=self.output_dir, width=50).grid(row=0, column=1, padx=5)
        tk.Button(output_frame, text="Seleccionar...", command=self.browse_output).grid(row=0, column=2)
        
        # Configuración de idioma
        lang_frame = tk.Frame(main_frame)
        lang_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(lang_frame, text="Idioma del Texto:").grid(row=0, column=0, sticky='w')
        lang_options = ['es', 'eng', 'fra', 'deu', 'por', 'ita']  # Códigos ISO 639-1
        tk.OptionMenu(lang_frame, self.language, *lang_options).grid(row=0, column=1, sticky='w')
        
        # Botón de conversión
        convert_frame = tk.Frame(main_frame)
        convert_frame.pack(fill=tk.X, pady=10)
        tk.Button(convert_frame, text="Extraer Texto", command=self.extract_text, bg='#4CAF50', fg='white').pack()
        
        # Área de texto con scroll
        text_frame = tk.Frame(main_frame)
        text_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        self.text_area = scrolledtext.ScrolledText(text_frame, wrap=tk.WORD, font=("Arial", 10))
        self.text_area.pack(fill=tk.BOTH, expand=True)
        
        # Botón de copiar
        copy_frame = tk.Frame(main_frame)
        copy_frame.pack(fill=tk.X, pady=5)
        tk.Button(copy_frame, text="Copiar Texto", command=self.copy_text).pack(side=tk.RIGHT)

    def browse_input(self):
        filetypes = (
            ("Imágenes", "*.jpg *.jpeg *.png *.bmp *.tiff"),
            ("Todos los archivos", "*.*")
        )
        path = filedialog.askopenfilename(title="Seleccionar imagen", filetypes=filetypes)
        if path:
            self.input_path.set(path)
            # Establecer carpeta destino como la misma del archivo
            self.output_dir.set(os.path.dirname(path))

    def browse_output(self):
        path = filedialog.askdirectory(title="Seleccionar carpeta de destino")
        if path:
            self.output_dir.set(path)

    def get_reader(self):
        """Inicializa el lector OCR solo cuando se necesita"""
        if self.reader is None:
            lang_map = {'es': 'es', 'eng': 'en', 'fra': 'fr', 'deu': 'de', 'por': 'pt', 'ita': 'it'}
            lang = lang_map.get(self.language.get(), 'es')
            self.reader = easyocr.Reader([lang, 'en'])  # Siempre incluir inglés como respaldo
        return self.reader

    def extract_text(self):
        if not self.input_path.get():
            messagebox.showerror("Error", "Selecciona una imagen primero")
            return
            
        try:
            # Realizar OCR con EasyOCR
            reader = self.get_reader()
            result = reader.readtext(self.input_path.get())
            
            # Extraer solo el texto de los resultados
            text = '\n'.join([item[1] for item in result])
            
            # Mostrar resultado
            self.text_area.delete(1.0, tk.END)
            self.text_area.insert(tk.END, text)
            
            # Guardar archivo
            if self.output_dir.get():
                filename = os.path.splitext(os.path.basename(self.input_path.get()))[0] + ".txt"
                save_path = os.path.join(self.output_dir.get(), filename)
                
                with open(save_path, 'w', encoding='utf-8') as f:
                    f.write(text)
                
                messagebox.showinfo("Éxito", f"Texto extraído y guardado en:\n{save_path}")
                
        except Exception as e:
            error_msg = f"Error al procesar la imagen:\n{str(e)}"
            print(error_msg)  # Imprimir en consola para debugging
            messagebox.showerror("Error", error_msg)

    def copy_text(self):
        text = self.text_area.get(1.0, tk.END)
        if text.strip():
            self.root.clipboard_clear()
            self.root.clipboard_append(text)
            messagebox.showinfo("Copiado", "Texto copiado al portapapeles")
        else:
            messagebox.showwarning("Advertencia", "No hay texto para copiar")

if __name__ == "__main__":
    root = tk.Tk()
    app = OCRApp(root)
    root.mainloop()