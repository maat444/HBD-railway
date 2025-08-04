import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk

class ImageEditor(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Editor de Imágenes")
        
        # Configurar tamaño mínimo de la ventana
        self.minsize(800, 700)
        
        # Frame principal
        main_frame = tk.Frame(self)
        main_frame.pack(expand=True, fill='both', padx=10, pady=10)
        
        # Frame para botones
        button_frame = tk.Frame(main_frame)
        button_frame.pack(side=tk.TOP, fill='x', pady=(0, 10))
        
        self.load_button = tk.Button(button_frame, text="Cargar Imagen", command=self.load_image)
        self.load_button.pack(side=tk.LEFT, padx=5)
        
        self.save_button = tk.Button(button_frame, text="Guardar Cambios", command=self.save_image)
        self.save_button.pack(side=tk.LEFT, padx=5)
        self.save_button.config(state=tk.DISABLED)
        
        # Canvas con scrollbars
        canvas_frame = tk.Frame(main_frame)
        canvas_frame.pack(expand=True, fill='both')
        
        self.canvas_width = 700
        self.canvas_height = 600
        self.canvas_color = "white"
        
        self.canvas = tk.Canvas(canvas_frame, 
                              width=self.canvas_width, 
                              height=self.canvas_height, 
                              bg=self.canvas_color)
        self.canvas.pack(expand=True, fill='both')

        self.image_pil = None
        self.image_tk = None
        self.image_item = None
        self.image_path = None
        self.image_resized_pil = None
        self.image_resized_tk = None

        self.initial_x = 0
        self.initial_y = 0
        self.current_x = 0
        self.current_y = 0
        self.resizing = False
        self.aspect_ratio = 1.0 # Default aspect ratio

        self.canvas.bind("<Button-1>", self.start_resize)
        self.canvas.bind("<B1-Motion>", self.resize_image)
        self.canvas.bind("<ButtonRelease-1>", self.stop_resize)

        self.status_label = tk.Label(main_frame, text="Cargue una imagen para empezar.")
        self.status_label.pack(pady=5)

    def load_image(self):
        try:
            file_path = filedialog.askopenfilename(
                initialdir=".",
                title="Seleccionar Imagen",
                filetypes=(("Archivos de imagen", "*.png;*.jpg;*.jpeg;*.bmp;*.gif"), 
                          ("Todos los archivos", "*.*"))
            )

            if file_path:
                self.image_path = file_path
                self.image_pil = Image.open(file_path)
                
                if self.image_pil.mode not in ('RGB', 'RGBA'):
                    self.image_pil = self.image_pil.convert('RGB')
                
                # Guardar las dimensiones originales
                self.original_width = self.image_pil.width
                self.original_height = self.image_pil.height
                self.aspect_ratio = self.original_width / self.original_height
                
                # Ajustar imagen al canvas manteniendo proporción
                self.auto_fit_image()
                self.status_label.config(text="Imagen cargada. Arrastra para ajustar tamaño.")
                self.save_button.config(state=tk.NORMAL)
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar la imagen: {str(e)}")

    def auto_fit_image(self):
        """Ajusta automáticamente la imagen al canvas."""
        if self.image_pil:
            # Calcular el factor de escala para ajustar al canvas
            width_ratio = self.canvas_width / self.original_width
            height_ratio = self.canvas_height / self.original_height
            scale_factor = min(width_ratio, height_ratio) * 0.9  # 90% del tamaño del canvas
            
            new_width = int(self.original_width * scale_factor)
            new_height = int(self.original_height * scale_factor)
            
            self.image_resized_pil = self.image_pil.resize(
                (new_width, new_height), 
                Image.Resampling.LANCZOS
            )
            self.image_resized_tk = ImageTk.PhotoImage(self.image_resized_pil)
            self.display_image()

    def display_image(self):
        """Displays the current image_resized_tk on the canvas."""
        if self.image_resized_tk:
            if self.image_item:
                self.canvas.delete(self.image_item) # Remove previous image if exists
            x_center = self.canvas_width / 2
            y_center = self.canvas_height / 2
            self.image_item = self.canvas.create_image(x_center, y_center, image=self.image_resized_tk)

    def start_resize(self, event):
        if self.image_item:
            self.resizing = True
            self.initial_x = event.x
            self.initial_y = event.y

    def resize_image(self, event):
        if self.resizing and self.image_pil:
            try:
                # Calcular el cambio relativo al movimiento del mouse
                delta_x = event.x - self.initial_x
                
                # Hacer el redimensionamiento más suave
                scale_change = 1 + (delta_x / self.canvas_width)
                
                # Calcular nuevas dimensiones manteniendo proporción
                current_width = self.image_resized_pil.width
                new_width = int(current_width * scale_change)
                new_height = int(new_width / self.aspect_ratio)
                
                # Limitar tamaño mínimo y máximo
                min_size = 50
                max_width = self.canvas_width * 1.5
                max_height = self.canvas_height * 1.5
                
                if min_size <= new_width <= max_width and min_size <= new_height <= max_height:
                    self.image_resized_pil = self.image_pil.resize(
                        (new_width, new_height), 
                        Image.Resampling.LANCZOS
                    )
                    self.image_resized_tk = ImageTk.PhotoImage(self.image_resized_pil)
                    self.display_image()
                    
                self.initial_x = event.x  # Actualizar posición inicial
            except Exception as e:
                self.status_label.config(text=f"Error al redimensionar: {str(e)}")

    def stop_resize(self, event):
        self.resizing = False
        self.initial_x = 0
        self.initial_y = 0
        self.current_x = 0
        self.current_y = 0

    def save_image(self):
        if self.image_resized_pil:
            try:
                file_path = filedialog.asksaveasfilename(
                    defaultextension=".png",
                    filetypes=(("Archivos PNG", "*.png"), ("Archivos JPG", "*.jpg"), ("Todos los archivos", "*.*")),
                    title="Guardar Imagen como"
                )
                
                if file_path:
                    # Crear fondo blanco
                    background = Image.new("RGB", (self.canvas_width, self.canvas_height), self.canvas_color)
                    
                    # Calcular posición central
                    x = max(0, int((self.canvas_width - self.image_resized_pil.width) / 2))
                    y = max(0, int((self.canvas_height - self.image_resized_pil.height) / 2))
                    
                    # Pegar imagen redimensionada
                    if self.image_resized_pil.mode == 'RGBA':
                        background.paste(self.image_resized_pil, (x, y), self.image_resized_pil)
                    else:
                        background.paste(self.image_resized_pil, (x, y))
                    
                    background.save(file_path, quality=95, optimize=True)
                    self.status_label.config(text=f"Imagen guardada exitosamente")
            except Exception as e:
                messagebox.showerror("Error", f"Error al guardar: {str(e)}")
                self.status_label.config(text="Error al guardar la imagen")
        else:
            self.status_label.config(text="No hay imagen para guardar.")

if __name__ == "__main__":
    app = ImageEditor()
    app.mainloop()