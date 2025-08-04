import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk, ImageOps
import cv2
import numpy as np

class ColoringPageGenerator:
    def __init__(self, root):
        self.root = root
        self.root.title("Generador de Páginas para Colorear")
        
        # Configurar la interfaz
        self.frame = tk.Frame(self.root)
        self.frame.pack(padx=10, pady=10)
        
        # Botones
        self.btn_upload = tk.Button(self.frame, text="Subir Imagen", command=self.upload_image)
        self.btn_upload.pack(side=tk.LEFT, padx=5)
        
        self.btn_process = tk.Button(self.frame, text="Procesar", command=self.process_image, state=tk.DISABLED)
        self.btn_process.pack(side=tk.LEFT, padx=5)
        
        self.btn_save = tk.Button(self.frame, text="Guardar", command=self.save_image, state=tk.DISABLED)
        self.btn_save.pack(side=tk.LEFT, padx=5)
        
        # Paneles de imagen
        self.panel_original = tk.Label(self.root)
        self.panel_original.pack(side=tk.LEFT, padx=10, pady=10)
        
        self.panel_processed = tk.Label(self.root)
        self.panel_processed.pack(side=tk.RIGHT, padx=10, pady=10)
        
        # Variables
        self.original_image = None
        self.processed_image = None
    
    def upload_image(self):
        file_path = filedialog.askopenfilename(filetypes=[("Image Files", "*.jpg *.jpeg *.png *.bmp")])
        if file_path:
            try:
                self.original_image = Image.open(file_path)
                self.display_image(self.original_image, self.panel_original, "Original")
                self.btn_process.config(state=tk.NORMAL)
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo abrir la imagen: {str(e)}")
    
    def process_image(self):
        if self.original_image:
            # Convertir a OpenCV format
            cv_image = cv2.cvtColor(np.array(self.original_image), cv2.COLOR_RGB2BGR)
            
            # Procesamiento de imagen
            gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
            blurred = cv2.GaussianBlur(gray, (5, 5), 0)
            edges = cv2.Canny(blurred, 30, 150)
            
            # Invertir colores y convertir a PIL
            inverted = cv2.bitwise_not(edges)
            self.processed_image = Image.fromarray(inverted)
            
            self.display_image(self.processed_image, self.panel_processed, "Procesada")
            self.btn_save.config(state=tk.NORMAL)
    
    def save_image(self):
        if self.processed_image:
            file_path = filedialog.asksaveasfilename(defaultextension=".png",
                                                     filetypes=[("PNG", "*.png"), 
                                                                ("JPEG", "*.jpg"),
                                                                ("All Files", "*.*")])
            if file_path:
                self.processed_image.save(file_path)
                messagebox.showinfo("Éxito", "Imagen guardada correctamente")
    
    def display_image(self, image, panel, title):
        # Redimensionar manteniendo aspect ratio
        width, height = image.size
        max_size = 500
        ratio = min(max_size/width, max_size/height)
        new_size = (int(width*ratio), int(height*ratio))
        resized = image.resize(new_size, Image.Resampling.LANCZOS)
        
        # Convertir para Tkinter
        tk_image = ImageTk.PhotoImage(resized)
        
        # Actualizar panel
        panel.config(image=tk_image)
        panel.image = tk_image
        panel.config(text=title, compound=tk.TOP)

if __name__ == "__main__":
    root = tk.Tk()
    app = ColoringPageGenerator(root)
    root.mainloop()