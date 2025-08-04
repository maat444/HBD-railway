import os
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk, ImageDraw

class ImageOrganizerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Organizador de Imágenes - Selección Mejorada")
        
        # Configuración
        self.dpi = 200
        self.page_width = int(8.5 * self.dpi)
        self.page_height = int(11 * self.dpi)
        self.scale_factor = 0.5
        
        # Datos de imágenes
        self.images = []
        self.selected_image = None
        self.drag_data = {"x": 0, "y": 0, "item": None}
        
        self.create_ui()
        self.setup_events()
    
    def create_ui(self):
        # Marco principal
        self.main_frame = tk.Frame(self.root)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Contenedor del canvas
        self.canvas_container = tk.Frame(self.main_frame)
        self.canvas_container.pack(side=tk.TOP, fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Canvas con scrollbar
        self.canvas = tk.Canvas(self.canvas_container, bg='white', 
                               width=self.page_width*self.scale_factor, 
                               height=600,
                               scrollregion=(0, 0, self.page_width*self.scale_factor, 
                                           self.page_height*self.scale_factor))
        
        self.v_scroll = tk.Scrollbar(self.canvas_container, orient=tk.VERTICAL, 
                                    command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.v_scroll.set)
        
        self.canvas.grid(row=0, column=0, sticky="nsew")
        self.v_scroll.grid(row=0, column=1, sticky="ns")
        self.canvas_container.grid_rowconfigure(0, weight=1)
        self.canvas_container.grid_columnconfigure(0, weight=1)
        
        self.draw_page_border()
        
        # Controles
        self.controls_frame = tk.Frame(self.main_frame)
        self.controls_frame.pack(fill=tk.X, pady=(5, 0))
        
        # Botones de control
        controls = [
            ("Cargar Imágenes", self.load_images),
            ("Rotar Derecha", lambda: self.rotate_image(90)),
            ("Rotar Izquierda", lambda: self.rotate_image(-90)),
            ("Agrandar (+)", lambda: self.scale_image(1.1)),
            ("Reducir (-)", lambda: self.scale_image(0.9)),
            ("Traer al Frente", self.bring_to_front),
            ("Enviar al Fondo", self.send_to_back),
            ("Guardar", self.save_composition),
            ("Deseleccionar", self.deselect_image)
        ]
        
        for text, command in controls:
            btn = tk.Button(self.controls_frame, text=text, command=command)
            btn.pack(side=tk.LEFT, padx=2)
        
        # Barra de estado
        self.status_bar = tk.Label(self.root, text="Listo", bd=1, relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(fill=tk.X)
    
    def draw_page_border(self):
        self.canvas.create_rectangle(
            0, 0, 
            self.page_width*self.scale_factor, 
            self.page_height*self.scale_factor,
            outline="black", width=2
        )
        
        margin = 1 * self.dpi * self.scale_factor
        self.canvas.create_rectangle(
            margin, margin,
            self.page_width*self.scale_factor - margin,
            self.page_height*self.scale_factor - margin,
            outline="gray", dash=(5, 5)
        )
    
    def setup_events(self):
        self.canvas.bind("<Button-1>", self.on_image_click)
        self.canvas.bind("<B1-Motion>", self.on_image_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_image_release)
        self.root.bind("<Delete>", self.delete_selected_image)
        self.root.bind("<Configure>", self.on_window_resize)
        self.canvas.bind_all("<MouseWheel>", self.on_mousewheel)
        self.root.bind("<Control-z>", self.bring_to_front)
        self.root.bind("<Control-x>", self.send_to_back)
        self.root.bind("<Escape>", lambda e: self.deselect_image())
    
    def load_images(self):
        file_paths = filedialog.askopenfilenames(
            title="Seleccionar imágenes",
            filetypes=[("Imágenes", "*.jpg *.jpeg *.png *.bmp *.gif"), ("Todos los archivos", "*.*")]
        )
        
        if not file_paths:
            return
        
        for file_path in file_paths:
            try:
                img = Image.open(file_path)
                
                # Redimensionar inicialmente
                max_size = (self.page_width//2, self.page_height//2)
                img.thumbnail(max_size, Image.LANCZOS)
                
                # Posición inicial escalonada
                x = 50 * self.scale_factor
                y = 50 * self.scale_factor + (len(self.images) * 20 * self.scale_factor)
                
                tk_img = ImageTk.PhotoImage(img)
                
                self.images.append({
                    "image": img,
                    "tk_image": tk_img,
                    "canvas_id": None,
                    "original_size": img.size,
                    "x": x,
                    "y": y,
                    "rotation": 0,
                    "scale": 1.0,
                    "file_path": file_path,
                    "z_order": len(self.images),
                    "selection_rect": None  # Para el borde de selección
                })
                
                self.display_image(len(self.images)-1)
                
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo cargar {os.path.basename(file_path)}: {str(e)}")
        
        self.update_status(f"{len(file_paths)} imágenes cargadas. Haz clic en cualquier imagen para seleccionarla.")
    
    def display_image(self, img_index):
        if img_index < 0 or img_index >= len(self.images):
            return
        
        img_data = self.images[img_index]
        
        # Eliminar elementos anteriores
        if img_data["canvas_id"] is not None:
            self.canvas.delete(img_data["canvas_id"])
        if img_data["selection_rect"] is not None:
            self.canvas.delete(img_data["selection_rect"])
        
        # Aplicar transformaciones
        img = img_data["image"].copy()
        
        # Escalar
        new_width = int(img_data["original_size"][0] * img_data["scale"])
        new_height = int(img_data["original_size"][1] * img_data["scale"])
        
        if new_width > 0 and new_height > 0:
            img = img.resize((new_width, new_height), Image.LANCZOS)
        
        # Rotar
        if img_data["rotation"] != 0:
            img = img.rotate(-img_data["rotation"], expand=True)
        
        # Convertir a PhotoImage
        tk_img = ImageTk.PhotoImage(img)
        img_data["tk_image"] = tk_img
        
        # Mostrar en canvas
        canvas_img = self.canvas.create_image(
            img_data["x"], img_data["y"],
            image=tk_img, anchor=tk.NW, tags=f"image_{img_index}"
        )
        img_data["canvas_id"] = canvas_img
        
        # Resaltar si está seleccionada
        if img_index == self.selected_image:
            self.highlight_selected_image(img_index)
        
        # Asegurar z-order correcto
        self.canvas.tag_raise(canvas_img)
    
    def highlight_selected_image(self, img_index):
        img_data = self.images[img_index]
        
        # Eliminar rectángulo de selección anterior si existe
        if img_data["selection_rect"] is not None:
            self.canvas.delete(img_data["selection_rect"])
        
        # Crear un rectángulo de selección alrededor de la imagen
        img_width = img_data["tk_image"].width()
        img_height = img_data["tk_image"].height()
        
        selection_rect = self.canvas.create_rectangle(
            img_data["x"], img_data["y"],
            img_data["x"] + img_width, img_data["y"] + img_height,
            outline="red", width=3, dash=(5, 5), tags=f"selection_{img_index}"
        )
        
        img_data["selection_rect"] = selection_rect
        self.canvas.tag_lower(selection_rect, img_data["canvas_id"])  # El rectángulo detrás de la imagen
    
    def on_image_click(self, event):
        # Obtener elementos en la posición del clic
        clicked_items = self.canvas.find_overlapping(event.x, event.y, event.x+1, event.y+1)
        
        if not clicked_items:
            self.deselect_image()
            return
        
        # Buscar la imagen de mayor z-order
        for item in reversed(clicked_items):
            tags = self.canvas.gettags(item)
            for tag in tags:
                if tag.startswith("image_"):
                    img_index = int(tag.split("_")[1])
                    self.select_image(img_index)
                    self.drag_data["x"] = event.x
                    self.drag_data["y"] = event.y
                    self.drag_data["item"] = img_index
                    return
    
    def select_image(self, img_index):
        if img_index == self.selected_image:
            return
        
        self.deselect_image()
        self.selected_image = img_index
        self.highlight_selected_image(img_index)
        
        img_data = self.images[img_index]
        self.update_status(f"Imagen seleccionada: {os.path.basename(img_data['file_path'])} | "
                         f"Tamaño: {img_data['original_size'][0]*img_data['scale']:.0f}x{img_data['original_size'][1]*img_data['scale']:.0f} | "
                         f"Escala: {img_data['scale']:.1f}x | Rotación: {img_data['rotation']}°")
    
    def deselect_image(self, event=None):
        if self.selected_image is not None:
            img_data = self.images[self.selected_image]
            if img_data["selection_rect"] is not None:
                self.canvas.delete(img_data["selection_rect"])
                img_data["selection_rect"] = None
        self.selected_image = None
        self.update_status("Listo. Haz clic en una imagen para seleccionarla.")
    
    # ... (resto de métodos se mantienen igual que en la versión anterior)

if __name__ == "__main__":
    root = tk.Tk()
    app = ImageOrganizerApp(root)
    root.mainloop()