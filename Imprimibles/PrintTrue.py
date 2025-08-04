import tkinter as tk
from tkinter import filedialog, messagebox, Canvas
from PIL import Image, ImageTk, ImageOps, ImageDraw  # Añadir ImageDraw

class ImageResizerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Ajustador de Imágenes para Impresión")
        self.root.geometry("800x600")
        self.root.iconbitmap("C:/Users/Usuario/Desktop/QR_code/Imprimibles/KSM1.ico")

        # Variables
        self.image = None
        self.crop_coords = None
        self.crop_rect = None
        self.scale_factor = 1.0  # Factor de escala para la visualización
        self.original_image = None  # Imagen original sin modificar
        self.target_width_cm = None
        self.target_height_cm = None
        
        self.aspect_ratio = None

        # Interfaz
        self.create_widgets()

    def create_widgets(self):
        # Frame para la imagen
        self.image_frame = tk.Frame(self.root, bg="white")
        self.image_frame.pack(fill=tk.BOTH, expand=True)
        self.image_frame = tk.Frame(self.root, bg="white")
        self.image_frame.pack(fill=tk.BOTH, expand=True)

        # Canvas para la imagen y el recorte
        self.canvas = tk.Canvas(self.image_frame, bg="white")
        self.canvas.pack(fill=tk.BOTH, expand=True)

        # Botones
        self.button_frame = tk.Frame(self.root)
        self.button_frame.pack(fill=tk.X, padx=10, pady=10)

        self.load_button = tk.Button(self.button_frame, text="Cargar Imagen", command=self.load_image)
        self.load_button.pack(side=tk.LEFT, padx=5)

        self.crop_button = tk.Button(self.button_frame, text="Recortar", command=self.select_size_and_crop)
        self.crop_button.pack(side=tk.LEFT, padx=5)

        self.save_button = tk.Button(self.button_frame, text="Guardar Imagen", command=self.save_image)
        self.save_button.pack(side=tk.LEFT, padx=5)

        # Añadir botón de retoque (inicialmente deshabilitado)
        self.retouch_button = tk.Button(self.button_frame, text="Retoque", 
                                      command=self.start_retouch, state='disabled')
        self.retouch_button.pack(side=tk.LEFT, padx=5)
        
        # Añadir botón para aplicar cambios de retoque
        self.apply_retouch_button = tk.Button(self.button_frame, text="Aplicar Retoque", 
                                            command=self.apply_retouch, state='disabled')
        self.apply_retouch_button.pack(side=tk.LEFT, padx=5)

        # Etiquetas para dimensiones
        self.size_frame = tk.Frame(self.root)
        self.size_frame.pack(fill=tk.X, padx=10)
        
        self.current_dims_label = tk.Label(self.size_frame, text="Selección actual: - x -")
        self.current_dims_label.pack(side=tk.LEFT, padx=5)
        
        self.target_dims_label = tk.Label(self.size_frame, text="Tamaño objetivo: - x -")
        self.target_dims_label.pack(side=tk.LEFT, padx=5)

    def load_image(self):
        file_path = filedialog.askopenfilename(filetypes=[("Image Files", "*.jpg;*.jpeg;*.png;*.bmp;*.gif")])
        if file_path:
            try:
                self.original_image = Image.open(file_path)
                self.image = self.original_image.copy()
                self.display_image()
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo cargar la imagen: {e}")

    def display_image(self):
        if self.image:
            # Calcular factor de escala
            display_width = 800
            display_height = 600
            img_width, img_height = self.image.size
            
            width_ratio = display_width / img_width
            height_ratio = display_height / img_height
            self.scale_factor = min(width_ratio, height_ratio)
            
            new_width = int(img_width * self.scale_factor)
            new_height = int(img_height * self.scale_factor)
            
            # Redimensionar para visualización
            display_image = self.image.copy()
            display_image.thumbnail((new_width, new_height))
            
            self.tk_image = ImageTk.PhotoImage(display_image)
            self.canvas.delete("all")
            self.canvas.config(width=new_width, height=new_height)
            self.canvas.create_image(0, 0, anchor="nw", image=self.tk_image)

    def select_size_and_crop(self):
        if not self.image:
            messagebox.showwarning("Aviso", "Primero debe cargar una imagen.")
            return

        # Mostrar diálogo para seleccionar tamaño
        size_dialog = tk.Toplevel(self.root)
        size_dialog.title("Seleccionar Tamaño")
        size_dialog.geometry("300x150")
        size_dialog.transient(self.root)
        size_dialog.grab_set()

        tk.Label(size_dialog, text="Seleccione el tamaño de salida:").pack(pady=10)

        def set_letter():
            self.target_width_cm = 21.6
            self.target_height_cm = 27.9
            self.aspect_ratio = 21.6 / 27.9
            size_dialog.destroy()
            self.start_crop()

        def set_legal():
            self.target_width_cm = 21.59
            self.target_height_cm = 35.56
            self.aspect_ratio = 21.59 / 35.56
            size_dialog.destroy()
            self.start_crop()

        tk.Button(size_dialog, text="Carta (21.6 x 27.9 cm)", command=set_letter).pack(pady=5)
        tk.Button(size_dialog, text="Oficio (21.59 x 35.56 cm)", command=set_legal).pack(pady=5)

    def start_crop(self):
        if self.image:
            self.crop_coords = []
            self.canvas.bind("<Button-1>", self.on_crop_start)
            self.canvas.bind("<B1-Motion>", self.on_crop_drag)
            self.canvas.bind("<ButtonRelease-1>", self.on_crop_end)

    def on_crop_start(self, event):
        self.crop_coords = [(event.x, event.y)]
        self.canvas.delete("crop_rect", "guide_text")

    def on_crop_drag(self, event):
        if self.crop_coords:
            x1, y1 = self.crop_coords[0]
            x2, y2 = event.x, event.y
            
            # Calcular altura basada en el ancho y la proporción
            width = abs(x2 - x1)
            height = width / self.aspect_ratio

            # Ajustar el punto final para mantener la proporción
            if y2 > y1:
                y2 = y1 + height
            else:
                y2 = y1 - height

            self.crop_coords = [self.crop_coords[0], (x2, y2)]
            self.draw_crop_rect()

    def on_crop_end(self, event):
        if self.crop_coords:
            x2, y2 = event.x, event.y
            
            # Ajustar el punto final para mantener la proporción
            x1, y1 = self.crop_coords[0]
            width = abs(x2 - x1)
            height = width / self.aspect_ratio
            
            if y2 > y1:
                y2 = y1 + height
            else:
                y2 = y1 - height
                
            self.crop_coords = [self.crop_coords[0], (x2, y2)]
            self.draw_crop_rect()
            
            # Preguntar si desea aplicar el recorte
            response = messagebox.askyesno(
                "Confirmar recorte",
                f"¿Desea aplicar el recorte con las dimensiones:\n{self.target_width_cm:.1f} x {self.target_height_cm:.1f} cm?"
            )
            
            if response:
                self.apply_crop()
            else:
                # Limpiar el recorte si se cancela
                self.crop_coords = None
                self.canvas.delete("crop_rect", "guide_text")
                self.current_dims_label.config(text="Selección actual: - x -")
                self.target_dims_label.config(text="Tamaño objetivo: - x -")

    def draw_crop_rect(self):
        if len(self.crop_coords) >= 2:
            self.canvas.delete("crop_rect", "guide_text")
            x1, y1 = self.crop_coords[0]
            x2, y2 = self.crop_coords[1]
            
            # Dibujar rectángulo de recorte
            self.canvas.create_rectangle(x1, y1, x2, y2, outline="red", width=2, tags="crop_rect")
            
            # Calcular y mostrar dimensiones reales
            real_width = abs(x2 - x1) / self.scale_factor
            real_height = abs(y2 - y1) / self.scale_factor
            
            # Mostrar las dimensiones objetivo
            self.current_dims_label.config(
                text=f"Selección actual: {self.target_width_cm:.1f} x {self.target_height_cm:.1f} cm"
            )
            self.target_dims_label.config(
                text=f"Tamaño en píxeles: {int(real_width)}x{int(real_height)}"
            )

    def set_size(self, width_cm, height_cm):
        # Convertir cm a píxeles (300 DPI)
        width_px = int(width_cm * 118.11)
        height_px = int(height_cm * 118.11)
        
        # Obtener coordenadas reales (sin escala)
        x1, y1 = self.crop_coords[0]
        x2, y2 = self.crop_coords[1]
        real_x1 = int(x1 / self.scale_factor)
        real_y1 = int(y1 / self.scale_factor)
        real_x2 = int(x2 / self.scale_factor)
        real_y2 = int(y2 / self.scale_factor)
        
        # Recortar y redimensionar
        cropped_image = self.original_image.crop((real_x1, real_y1, real_x2, real_y2))
        self.image = cropped_image.resize((width_px, height_px), Image.LANCZOS)
        self.display_image()

    def apply_crop(self):
        if self.crop_coords and len(self.crop_coords) == 2:
            try:
                # Convertir cm a píxeles (300 DPI)
                width_px = int(self.target_width_cm * 118.11)
                height_px = int(self.target_height_cm * 118.11)
                
                # Obtener coordenadas reales (sin escala)
                x1, y1 = self.crop_coords[0]
                x2, y2 = self.crop_coords[1]
                real_x1 = int(min(x1, x2) / self.scale_factor)
                real_y1 = int(min(y1, y2) / self.scale_factor)
                real_x2 = int(max(x1, x2) / self.scale_factor)
                real_y2 = int(max(y1, y2) / self.scale_factor)
                
                # Recortar la imagen original
                cropped_image = self.original_image.crop((real_x1, real_y1, real_x2, real_y2))
                
                # Convertir a RGB si es necesario
                if cropped_image.mode != 'RGB':
                    cropped_image = cropped_image.convert('RGB')
                
                # Redimensionar directamente al tamaño objetivo
                self.image = cropped_image.resize((width_px, height_px), Image.LANCZOS)
                self.display_image()
                
                # Habilitar el botón de retoque después del recorte
                self.retouch_button.config(state='normal')
                
            except Exception as e:
                messagebox.showerror("Error", f"Error al procesar la imagen: {e}")

    def start_retouch(self):
        """Iniciar modo de retoque"""
        self.is_retouching = True
        self.retouch_points = []
        self.temp_shape = None
        self.retouch_button.config(state='disabled')
        self.apply_retouch_button.config(state='normal')
        
        # Cambiar el cursor a cruz
        self.canvas.config(cursor="crosshair")
        
        # Vincular eventos del mouse
        self.canvas.bind("<Button-1>", self.on_retouch_start)
        self.canvas.bind("<B1-Motion>", self.on_retouch_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_retouch_end)
        
        messagebox.showinfo("Retoque", 
            "Dibuje un rectángulo sobre el área que desea blanquear.\n"
            "Haga clic y arrastre para seleccionar el área.")

    def on_retouch_start(self, event):
        """Iniciar una nueva selección de retoque"""
        self.retouch_points = [(event.x, event.y)]
        self.temp_shape = None

    def on_retouch_drag(self, event):
        """Actualizar el área de retoque mientras se arrastra"""
        if len(self.retouch_points) == 1:
            x1, y1 = self.retouch_points[0]
            x2, y2 = event.x, event.y
            
            # Eliminar rectángulo temporal anterior
            if self.temp_shape:
                self.canvas.delete(self.temp_shape)
            
            # Dibujar nuevo rectángulo temporal
            self.temp_shape = self.canvas.create_rectangle(
                x1, y1, x2, y2,
                outline="red",
                width=2,
                dash=(5, 5),
                tags="retouch_preview"
            )

    def on_retouch_end(self, event):
        """Finalizar la selección y aplicar el blanqueado"""
        if len(self.retouch_points) == 1:
            x1, y1 = self.retouch_points[0]
            x2, y2 = event.x, event.y
            
            # Convertir a coordenadas reales
            real_x1 = int(min(x1, x2) / self.scale_factor)
            real_y1 = int(min(y1, y2) / self.scale_factor)
            real_x2 = int(max(x1, x2) / self.scale_factor)
            real_y2 = int(max(y1, y2) / self.scale_factor)
            
            # Confirmar si desea blanquear el área
            if messagebox.askyesno("Confirmar", "¿Desea blanquear el área seleccionada?"):
                # Crear un rectángulo blanco en la imagen
                draw = ImageDraw.Draw(self.image)
                draw.rectangle(
                    [real_x1, real_y1, real_x2, real_y2],
                    fill="white"
                )
                
                # Actualizar la visualización
                self.display_image()
            
            # Limpiar la selección temporal
            self.canvas.delete("retouch_preview")
            self.temp_shape = None

    def apply_retouch(self):
        """Aplicar los cambios de retoque y preparar para guardar"""
        self.is_retouching = False
        self.canvas.config(cursor="")
        self.canvas.unbind("<Button-1>")
        self.canvas.unbind("<B1-Motion>")
        self.canvas.unbind("<ButtonRelease-1>")
        self.apply_retouch_button.config(state='disabled')
        self.retouch_button.config(state='normal')  # Permitir más retoques si es necesario
        
        messagebox.showinfo("Retoque", "Retoques aplicados. Puede continuar con más retoques o guardar la imagen.")

    def save_image(self):
        if not self.image:
            messagebox.showwarning("Aviso", "No hay imagen para guardar.")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".jpg",
            filetypes=[("JPEG", "*.jpg"), ("PNG", "*.png")]
        )
        if file_path:
            try:
                self.image.save(file_path)
                messagebox.showinfo("Éxito", "Imagen guardada correctamente.")
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo guardar la imagen: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = ImageResizerApp(root)
    root.mainloop()