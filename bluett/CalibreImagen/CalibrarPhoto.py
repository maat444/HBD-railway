import tkinter as tk
from tkinter import filedialog, Scale, ttk
from PIL import Image, ImageTk, ImageEnhance
import colorsys

class ColorCalibrationApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Calibración de Colores para Impresión")

        # Variables para los ajustes de color
        self.red_scale = tk.DoubleVar(value=1.0)
        self.green_scale = tk.DoubleVar(value=1.0)
        self.blue_scale = tk.DoubleVar(value=1.0)
        self.brightness_scale = tk.DoubleVar(value=1.0)
        self.contrast_scale = tk.DoubleVar(value=1.0)
        self.saturation_scale = tk.DoubleVar(value=1.0)

        # Crear la interfaz
        self.create_widgets()

    def create_widgets(self):
        # Frame principal
        main_frame = ttk.Frame(self.root)
        main_frame.pack(expand=True, fill='both', padx=10, pady=10)

        # Frame izquierdo para controles
        control_frame = ttk.LabelFrame(main_frame, text="Controles de ajuste")
        control_frame.pack(side='left', fill='y', padx=5, pady=5)

        # Botón para cargar la imagen
        self.load_button = ttk.Button(control_frame, text="Cargar Imagen", command=self.load_image)
        self.load_button.pack(pady=10)

        # Escalas para ajustar los colores
        scales = [
            ("Rojo", self.red_scale),
            ("Verde", self.green_scale),
            ("Azul", self.blue_scale),
            ("Brillo", self.brightness_scale),
            ("Contraste", self.contrast_scale),
            ("Saturación", self.saturation_scale)
        ]

        for label, scale in scales:
            frame = ttk.Frame(control_frame)
            frame.pack(fill='x', padx=5, pady=2)
            ttk.Label(frame, text=label).pack(side='left')
            ttk.Scale(frame, from_=0.0, to=2.0, variable=scale, orient='horizontal',
                     command=self.update_image).pack(side='right', fill='x', expand=True)

        # Botón para guardar
        self.save_button = ttk.Button(control_frame, text="Guardar Imagen", command=self.save_image)
        self.save_button.pack(pady=10)

        # Canvas para mostrar la imagen
        self.canvas_frame = ttk.LabelFrame(main_frame, text="Previsualización")
        self.canvas_frame.pack(side='right', fill='both', expand=True, padx=5, pady=5)
        
        self.canvas = tk.Canvas(self.canvas_frame)
        self.canvas.pack(fill='both', expand=True)

    def load_image(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("Image files", "*.jpg;*.jpeg;*.png;*.bmp;*.gif")])
        if file_path:
            self.original_image = Image.open(file_path)
            self.resize_and_show_image()

    def resize_and_show_image(self):
        # Calcular el tamaño para ajustar al canvas
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()
        img_width, img_height = self.original_image.size
        
        ratio = min(canvas_width/img_width, canvas_height/img_height)
        new_size = (int(img_width * ratio), int(img_height * ratio))
        
        self.working_image = self.original_image.resize(new_size, Image.Resampling.LANCZOS)
        self.update_image()

    def update_image(self, _=None):
        if hasattr(self, 'working_image'):
            # Aplicar ajustes básicos
            image = self.working_image.copy()
            
            # Aplicar brillo, contraste y saturación
            enhancers = [
                (ImageEnhance.Brightness, self.brightness_scale.get()),
                (ImageEnhance.Contrast, self.contrast_scale.get()),
                (ImageEnhance.Color, self.saturation_scale.get())
            ]
            
            for enhancer_class, value in enhancers:
                image = enhancer_class(image).enhance(value)

            # Aplicar ajustes RGB
            r, g, b = image.split()
            r = r.point(lambda i: i * self.red_scale.get())
            g = g.point(lambda i: i * self.green_scale.get())
            b = b.point(lambda i: i * self.blue_scale.get())
            
            adjusted_image = Image.merge("RGB", (r, g, b))
            self.display_image = ImageTk.PhotoImage(adjusted_image)
            self.canvas.create_image(
                self.canvas.winfo_width()/2,
                self.canvas.winfo_height()/2,
                anchor=tk.CENTER,
                image=self.display_image
            )

    def save_image(self):
        if hasattr(self, 'working_image'):
            file_path = filedialog.asksaveasfilename(
                defaultextension=".png",
                filetypes=[("PNG files", "*.png"), ("JPEG files", "*.jpg")]
            )
            if file_path:
                # Aplicar todos los ajustes a la imagen original antes de guardar
                image = self.original_image.copy()
                
                # Aplicar ajustes en la imagen original
                enhancers = [
                    (ImageEnhance.Brightness, self.brightness_scale.get()),
                    (ImageEnhance.Contrast, self.contrast_scale.get()),
                    (ImageEnhance.Color, self.saturation_scale.get())
                ]
                
                for enhancer_class, value in enhancers:
                    image = enhancer_class(image).enhance(value)

                r, g, b = image.split()
                r = r.point(lambda i: i * self.red_scale.get())
                g = g.point(lambda i: i * self.green_scale.get())
                b = b.point(lambda i: i * self.blue_scale.get())
                
                final_image = Image.merge("RGB", (r, g, b))
                final_image.save(file_path)

if __name__ == "__main__":
    root = tk.Tk()
    app = ColorCalibrationApp(root)
    root.mainloop()