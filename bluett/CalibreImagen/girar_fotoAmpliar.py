import os
from tkinter import Tk, Button, Label, filedialog, messagebox, Frame, ttk, Toplevel, StringVar, Radiobutton, Listbox, BooleanVar, Checkbutton
from PIL import Image, ImageTk
from tkinter import Canvas, BOTH
import math

class ImageRotator:
    def __init__(self, root):
        self.root = root
        self.root.title("Rotación de Imágenes")
        self.root.geometry("800x600")
        self.imagenes = []  # Lista de tuplas (ruta, imagen_original, imagen_preview, angulo)
        self.zoom_factor = 1.0
        self.current_image = None
        self.tamanos_disponibles = {
            "630x900 → 1260x1800": (1260, 1800),
            "800x1200 → 1600x2400": (1600, 2400),
            "1000x1500 → 2000x3000": (2000, 3000)
        }
        self.image_checkboxes = {}  # Para almacenar los checkboxes
        self.selected_images = {}   # Para almacenar las selecciones
        self.setup_ui()
        self.setup_image_viewer()
        self.setup_cleanup_button()

    def setup_ui(self):
        # Frame principal con dos paneles
        self.frame_principal = Frame(self.root)
        self.frame_principal.pack(padx=10, pady=10, expand=True, fill=BOTH)

        # Panel izquierdo para miniaturas
        self.frame_miniaturas = Frame(self.frame_principal)
        self.frame_miniaturas.pack(side='left', fill=BOTH, expand=True)

        # Crear frame contenedor con scrollbar
        self.scroll_frame = Frame(self.frame_miniaturas)
        self.scroll_frame.pack(expand=True, fill=BOTH)

        # Scrollbar vertical
        self.scrollbar = ttk.Scrollbar(self.scroll_frame)
        self.scrollbar.pack(side='right', fill='y')

        # Canvas para mostrar las miniaturas
        self.canvas = Canvas(self.scroll_frame, yscrollcommand=self.scrollbar.set)
        self.canvas.pack(expand=True, fill=BOTH)
        self.scrollbar.config(command=self.canvas.yview)

        # Frame interno para el contenido del canvas
        self.inner_frame = Frame(self.canvas)
        self.canvas_frame = self.canvas.create_window((0, 0), window=self.inner_frame, anchor='nw')

        # Configurar eventos para el scroll
        self.canvas.bind('<Configure>', self.on_canvas_configure)
        self.inner_frame.bind('<Configure>', self.on_frame_configure)
        self.canvas.bind_all("<MouseWheel>", self.on_mousewheel)

        # Frame para botones principales
        self.frame_botones = Frame(self.frame_miniaturas)
        self.frame_botones.pack(fill='x', pady=10)

        # Botones
        self.btn_seleccionar = Button(self.frame_botones, text="Seleccionar imágenes", command=self.seleccionar_imagenes)
        self.btn_seleccionar.pack(side='left', padx=5)

        self.btn_agregar = Button(self.frame_botones, text="Agregar más imágenes", command=self.agregar_imagenes)
        self.btn_agregar.pack(side='left', padx=5)

        self.btn_rotar = Button(self.frame_botones, text="Rotar 90°", command=self.rotar_previews, state='disabled')
        self.btn_rotar.pack(side='left', padx=5)

        self.btn_guardar = Button(self.frame_botones, text="Guardar imágenes", command=self.guardar_imagenes, state='disabled')
        self.btn_guardar.pack(side='left', padx=5)

        # Agregar botón de ampliar después del botón de rotar
        self.btn_ampliar = Button(self.frame_botones, text="Ampliar imágenes", 
                                command=self.mostrar_opciones_ampliacion, state='disabled')
        self.btn_ampliar.pack(side='left', padx=5)

    def on_canvas_configure(self, event):
        # Asegurar que el canvas se ajuste correctamente
        width = event.width
        self.canvas.itemconfig(self.canvas_frame, width=width)
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def on_frame_configure(self, event):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        # Ajustar el ancho del frame interno al canvas
        self.canvas.itemconfig(self.canvas_frame, width=self.canvas.winfo_width())

    def on_mousewheel(self, event):
        if self.canvas.winfo_containing(event.x_root, event.y_root) == self.canvas:
            self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")

    def setup_image_viewer(self):
        # Panel derecho para vista detallada
        self.frame_viewer = Frame(self.frame_principal)
        self.frame_viewer.pack(side='right', fill=BOTH, expand=True)

        # Canvas para imagen ampliada
        self.viewer_canvas = Canvas(self.frame_viewer)
        self.viewer_canvas.pack(expand=True, fill=BOTH)

        # Controles de zoom
        self.frame_zoom = Frame(self.frame_viewer)
        self.frame_zoom.pack(fill='x', pady=5)

        self.btn_zoom_in = Button(self.frame_zoom, text="Zoom +", command=self.zoom_in)
        self.btn_zoom_in.pack(side='left', padx=5)

        self.btn_zoom_out = Button(self.frame_zoom, text="Zoom -", command=self.zoom_out)
        self.btn_zoom_out.pack(side='left', padx=5)

        self.btn_reset_zoom = Button(self.frame_zoom, text="Reset Zoom", command=self.reset_zoom)
        self.btn_reset_zoom.pack(side='left', padx=5)

    def setup_cleanup_button(self):
        # Botón de limpieza en la parte inferior
        self.btn_limpiar = Button(self.root, text="Limpiar todo", 
                                command=self.limpiar_todo,
                                bg='#ff9999',
                                width=20,
                                height=2)
        self.btn_limpiar.pack(side='bottom', pady=10)

    def limpiar_todo(self):
        # Limpiar canvas y listas
        self.canvas.delete("all")
        self.viewer_canvas.delete("all")
        self.imagenes.clear()
        self.image_checkboxes.clear()
        self.selected_images.clear()
        self.current_image = None
        
        # Resetear estado de botones
        self.btn_rotar.config(state='disabled')
        self.btn_guardar.config(state='disabled')
        self.btn_ampliar.config(state='disabled')
        
        # Cerrar ventanas adicionales si están abiertas
        if hasattr(self, 'ventana_ampliacion') and self.ventana_ampliacion:
            self.ventana_ampliacion.destroy()
            
        messagebox.showinfo("Limpieza completada", 
            "La interfaz ha sido limpiada. Puede cargar nuevas imágenes.")

    def seleccionar_imagenes(self):
        self.imagenes.clear()
        self.canvas.delete("all")
        self.agregar_imagenes()

    def agregar_imagenes(self):
        archivos = filedialog.askopenfilenames(
            title="Seleccionar imágenes",
            filetypes=(("Imágenes", "*.jpg;*.jpeg;*.png"), ("Todos los archivos", "*.*"))
        )
        if archivos:
            for archivo in archivos:
                try:
                    imagen_original = Image.open(archivo)
                    # Crear preview manteniendo la proporción
                    preview = imagen_original.copy()
                    preview.thumbnail((150, 150), Image.Resampling.LANCZOS)
                    preview_tk = ImageTk.PhotoImage(preview)
                    
                    self.imagenes.append({
                        'ruta': archivo,
                        'original': imagen_original,
                        'preview': preview_tk,
                        'angulo': 0
                    })
                except Exception as e:
                    messagebox.showerror("Error", 
                        f"Error al cargar {os.path.basename(archivo)}: {str(e)}")
            
            if self.imagenes:
                self.mostrar_previews()
                self.btn_rotar.config(state='normal')
                self.btn_ampliar.config(state='normal')
                messagebox.showinfo("Éxito", "Imágenes agregadas correctamente")

    def mostrar_previews(self):
        # Limpiar el frame interno primero
        for widget in self.inner_frame.winfo_children():
            widget.destroy()

        self.image_checkboxes.clear()
        self.canvas.delete("all")
        
        # Asegurarse de que el frame interno tenga un ancho mínimo
        self.inner_frame.grid_columnconfigure(0, minsize=100)
        
        row = 0
        col = 0
        max_cols = 3  # Número fijo de columnas para mejor organización

        for i, img in enumerate(self.imagenes):
            try:
                # Crear frame para cada imagen
                frame_img = Frame(self.inner_frame, padx=5, pady=5)
                frame_img.grid(row=row, column=col, sticky='nsew', padx=5, pady=5)
                
                # Mostrar preview con referencia persistente
                label_img = Label(frame_img, image=img['preview'])
                label_img.image = img['preview']  # Mantener referencia
                label_img.pack()

                # Información del tamaño
                img_size = Image.open(img['ruta']).size
                Label(frame_img, 
                     text=f"{img_size[0]}x{img_size[1]} px",
                     font=('Arial', 8)).pack()

                # Checkbox
                var = BooleanVar()
                cb = Checkbutton(frame_img, variable=var, 
                               command=lambda idx=i: self.on_checkbox_click(idx))
                cb.pack()
                self.image_checkboxes[i] = var

                # Actualizar posición
                col += 1
                if col >= max_cols:
                    col = 0
                    row += 1

            except Exception as e:
                print(f"Error mostrando imagen {i}: {str(e)}")
                continue

        # Actualizar la región scrollable
        self.inner_frame.update_idletasks()
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        
        # Ajustar el ancho del frame interno al canvas
        self.canvas.bind('<Configure>', lambda e: self.canvas.configure(
            scrollregion=self.canvas.bbox("all")))

    def on_checkbox_click(self, index):
        if self.image_checkboxes[index].get():
            self.selected_images[index] = self.imagenes[index]
        else:
            self.selected_images.pop(index, None)
        
        # Habilitar/deshabilitar botón de ampliar
        self.btn_ampliar.config(state='normal' if self.selected_images else 'disabled')

    def rotar_previews(self):
        for img in self.imagenes:
            preview = Image.open(img['ruta'])
            preview.thumbnail((100, 100))
            preview = preview.rotate(-90, expand=True)
            img['preview'] = ImageTk.PhotoImage(preview)
            img['angulo'] = 90
        
        self.mostrar_previews()
        self.btn_guardar.config(state='normal')
        messagebox.showinfo("Éxito", "Imágenes rotadas en vista previa")

    def guardar_imagenes(self):
        carpeta_destino = filedialog.askdirectory(title="Seleccionar carpeta de destino")
        if not carpeta_destino:
            return

        progreso = ttk.Progressbar(self.frame_principal, length=300, mode='determinate')
        progreso.pack(pady=10)
        
        for i, img in enumerate(self.imagenes):
            try:
                imagen_rotada = img['original'].rotate(-90, expand=True)  # Cambiado a -90 grados
                nombre_archivo = os.path.basename(img['ruta'])
                ruta_guardado = os.path.join(carpeta_destino, f"rotada_{nombre_archivo}")
                imagen_rotada.save(ruta_guardado, quality=95)
                progreso['value'] = ((i + 1) / len(self.imagenes)) * 100
                self.root.update()
            except Exception as e:
                messagebox.showerror("Error", f"Error al guardar {nombre_archivo}: {str(e)}")

        progreso.pack_forget()
        messagebox.showinfo("Éxito", "Todas las imágenes han sido guardadas correctamente")

    def on_double_click(self, event):
        # Encontrar la imagen clickeada
        x = self.canvas.canvasx(event.x)
        y = self.canvas.canvasy(event.y)
        for i, img in enumerate(self.imagenes):
            if hasattr(img, 'canvas_coords'):
                x1, y1 = img['canvas_coords']
                if x1 <= x <= x1 + 100 and y1 <= y1 + 100:
                    self.mostrar_imagen_ampliada(i)
                    break

    def mostrar_imagen_ampliada(self, index):
        self.current_image = self.imagenes[index]
        self.reset_zoom()
        self.actualizar_viewer()

    def actualizar_viewer(self):
        if not self.current_image:
            return

        # Calcular nuevo tamaño manteniendo proporciones
        img = self.current_image['original']
        width = int(img.width * self.zoom_factor)
        height = int(img.height * self.zoom_factor)
        
        # Redimensionar manteniendo calidad
        resized = img.resize((width, height), Image.Resampling.LANCZOS)
        
        # Actualizar imagen en viewer
        photo = ImageTk.PhotoImage(resized)
        self.viewer_canvas.delete("all")
        self.viewer_canvas.create_image(0, 0, anchor='nw', image=photo)
        self.viewer_canvas.image = photo  # Mantener referencia

    def zoom_in(self):
        self.zoom_factor *= 1.2
        self.actualizar_viewer()

    def zoom_out(self):
        self.zoom_factor /= 1.2
        if self.zoom_factor < 0.1:
            self.zoom_factor = 0.1
        self.actualizar_viewer()

    def reset_zoom(self):
        if self.current_image:
            # Calcular zoom óptimo inicial
            viewer_width = self.viewer_canvas.winfo_width()
            viewer_height = self.viewer_canvas.winfo_height()
            img_width = self.current_image['original'].width
            img_height = self.current_image['original'].height
            
            width_ratio = viewer_width / img_width
            height_ratio = viewer_height / img_height
            self.zoom_factor = min(width_ratio, height_ratio) * 0.9
            self.actualizar_viewer()

    def calcular_factor_ampliacion(self, ancho, alto):
        # Factores de ampliación más agresivos
        factores = [2.0, 3.0, 4.0]  # Duplicar, triplicar o cuadruplicar
        
        # Encontrar el factor más apropiado que mantenga la calidad
        for factor in factores:
            nuevo_ancho = ancho * factor
            nuevo_alto = alto * factor
            
            # Verificar que no exceda límites razonables para impresión
            if nuevo_ancho <= 4000 and nuevo_alto <= 4000:
                return factor
                
        # Si la imagen ya es muy grande, usar el factor más pequeño
        return 2.0

    def mostrar_opciones_ampliacion(self):
        if not self.selected_images:
            messagebox.showwarning("Advertencia", "Seleccione al menos una imagen")
            return

        self.ventana_ampliacion = Toplevel(self.root)
        self.ventana_ampliacion.title("Opciones de ampliación")
        self.ventana_ampliacion.geometry("500x400")

        # Crear frame principal con scroll
        main_frame = Frame(self.ventana_ampliacion)
        main_frame.pack(expand=True, fill=BOTH)

        # Crear canvas con scrollbar
        canvas = Canvas(main_frame)
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = Frame(canvas)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        # Empaquetar elementos
        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        Label(scrollable_frame, text="Previsualización de ampliación", 
              font=('Arial', 12, 'bold')).pack(pady=10)

        for idx, img in self.selected_images.items():
            frame_info = Frame(scrollable_frame)
            frame_info.pack(pady=5, fill='x', padx=10)

            img_actual = Image.open(img['ruta'])
            ancho_actual, alto_actual = img_actual.size
            factor = self.calcular_factor_ampliacion(ancho_actual, alto_actual)
            nuevo_ancho = int(ancho_actual * factor)
            nuevo_alto = int(alto_actual * factor)

            # Mostrar información más detallada
            Label(frame_info, text=f"Archivo: {os.path.basename(img['ruta'])}", 
                  font=('Arial', 10, 'bold')).pack()
            Label(frame_info, 
                  text=f"Dimensiones actuales: {ancho_actual}x{alto_actual} px").pack()
            Label(frame_info, 
                  text=f"Nuevas dimensiones: {nuevo_ancho}x{nuevo_alto} px").pack()
            Label(frame_info, 
                  text=f"Factor de ampliación: {factor}x", 
                  font=('Arial', 10, 'bold')).pack()

        Button(scrollable_frame, text="Aplicar ampliación",
               command=self.aplicar_ampliacion,
               width=20, height=2).pack(pady=20)

        # Agregar evento de mousewheel para scroll
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        canvas.bind_all("<MouseWheel>", on_mousewheel)

        # Ajustar tamaño mínimo de la ventana
        self.ventana_ampliacion.update()
        min_height = min(400, scrollable_frame.winfo_reqheight() + 50)
        self.ventana_ampliacion.geometry(f"500x{min_height}")

    def aplicar_ampliacion(self):
        resultado = messagebox.askyesno("Confirmar ampliación", 
            "¿Desea guardar las imágenes ampliadas?")
        
        if resultado:
            carpeta_destino = filedialog.askdirectory(
                title="Seleccionar carpeta para guardar imágenes ampliadas")
            
            if carpeta_destino:
                for idx, img in self.selected_images.items():
                    try:
                        img_original = Image.open(img['ruta'])
                        ancho_actual, alto_actual = img_original.size
                        factor = self.calcular_factor_ampliacion(ancho_actual, alto_actual)
                        
                        nuevo_ancho = int(ancho_actual * factor)
                        nuevo_alto = int(alto_actual * factor)
                        
                        img_ampliada = img_original.resize(
                            (nuevo_ancho, nuevo_alto), 
                            Image.Resampling.LANCZOS
                        )
                        
                        nombre_archivo = os.path.basename(img['ruta'])
                        nombre_base, extension = os.path.splitext(nombre_archivo)
                        nuevo_nombre = f"{nombre_base}_ampliada{extension}"
                        ruta_guardado = os.path.join(carpeta_destino, nuevo_nombre)
                        
                        img_ampliada.save(ruta_guardado, quality=95)
                        
                    except Exception as e:
                        messagebox.showerror("Error", 
                            f"Error al procesar {nombre_archivo}: {str(e)}")
                        continue

                messagebox.showinfo("Éxito", 
                    "Las imágenes han sido ampliadas y guardadas correctamente")

        self.ventana_ampliacion.destroy()

# Crear y ejecutar la aplicación
if __name__ == "__main__":
    root = Tk()
    app = ImageRotator(root)
    root.mainloop()