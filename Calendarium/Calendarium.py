import tkinter as tk
from tkinter import font, colorchooser, filedialog, ttk
import calendar
from PIL import Image, ImageDraw, ImageFont

class ScrolledFrame(ttk.Frame):
    def __init__(self, container, *args, **kwargs):
        super().__init__(container, *args, **kwargs)
        
        # Crear canvas y scrollbars
        self.canvas = tk.Canvas(self)
        scrollbar_y = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        scrollbar_x = ttk.Scrollbar(self, orient="horizontal", command=self.canvas.xview)
        self.scrollable_frame = ttk.Frame(self.canvas)

        # Configurar el scrolling
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(
                scrollregion=self.canvas.bbox("all")
            )
        )
        
        # Crear ventana dentro del canvas que contiene el frame
        self.canvas_frame = self.canvas.create_window(
            (0, 0),
            window=self.scrollable_frame,
            anchor="nw",
            tags="frame"
        )
        
        # Configurar scrollbars
        self.canvas.configure(
            yscrollcommand=scrollbar_y.set,
            xscrollcommand=scrollbar_x.set
        )
        
        # Manejar el redimensionamiento
        self.canvas.bind('<Configure>', self._on_canvas_configure)
        
        # Empaquetar los componentes
        scrollbar_y.pack(side="right", fill="y")
        scrollbar_x.pack(side="bottom", fill="x")
        self.canvas.pack(side="left", fill="both", expand=True)
    
    def _on_canvas_configure(self, event):
        # Ajustar el ancho del frame scrollable al canvas
        self.canvas.itemconfig(
            self.canvas_frame,
            width=event.width
        )

class CalendarioApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Calendario Personalizable")

        # Configuración inicial
        self.year = 2025
        self.month = 1
        self.font_color = "black"
        self.font_family = "Sylfaen"
        self.font_size = 12
        self.view_mode = "month"  # "month" o "year"
        
        # Diccionario de meses en español
        self.meses = {
            1: "Enero", 2: "Febrero", 3: "Marzo", 
            4: "Abril", 5: "Mayo", 6: "Junio",
            7: "Julio", 8: "Agosto", 9: "Septiembre", 
            10: "Octubre", 11: "Noviembre", 12: "Diciembre"
        }
        
        # y agregar el offset para el 1 de enero de 2025
        self.first_day_offset = 2  # 0=Lunes, 1=Martes, 2=Miércoles
        
        # Ajustar tamaño del canvas
        self.canvas_width = 1000
        self.canvas_height = 600

        # Obtener dimensiones de la pantalla
        self.screen_width = root.winfo_screenwidth()
        self.screen_height = root.winfo_screenheight()
        
        # Calcular tamaños mínimos y máximos (más generosos)
        self.min_width = min(800, self.screen_width - 100)
        self.min_height = min(600, self.screen_height - 100)
        self.max_width = int(self.screen_width * 0.95)  # Aumentado a 95%
        self.max_height = int(self.screen_height * 0.90)  # Aumentado a 90%
        
        # Establecer límites de la ventana
        root.minsize(self.min_width, self.min_height)
        root.maxsize(self.max_width, self.max_height)
        
        # Ajustar tamaño inicial más generoso
        initial_width = min(1024, self.max_width)
        initial_height = min(768, self.max_height)
        x = (self.screen_width - initial_width) // 2
        y = (self.screen_height - initial_height) // 2
        root.geometry(f"{initial_width}x{initial_height}+{x}+{y}")

        # Frame principal dividido en dos columnas
        main_container = ttk.Frame(root)
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Frame izquierdo para el calendario
        left_frame = ttk.Frame(main_container)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Frame superior para controles de navegación
        nav_frame = ttk.Frame(left_frame)
        nav_frame.pack(fill="x", pady=5)

        self.prev_btn = tk.Button(nav_frame, text="<", command=self.prev_month)
        self.prev_btn.pack(side=tk.LEFT, padx=5)
        
        self.view_btn = tk.Button(nav_frame, text="Ver año", command=self.toggle_view)
        self.view_btn.pack(side=tk.LEFT, padx=5)
        
        self.next_btn = tk.Button(nav_frame, text=">", command=self.next_month)
        self.next_btn.pack(side=tk.LEFT, padx=5)

        # Título
        self.label = tk.Label(left_frame, text="Calendario 2025 - Colombia", 
                            font=("Arial", 16))
        self.label.pack(pady=10)

        # Canvas para el calendario
        self.canvas = tk.Canvas(left_frame, bg='white')
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=10)

        # Frame derecho para botones y controles
        right_frame = ttk.Frame(main_container)
        right_frame.pack(side=tk.RIGHT, fill="y", padx=10)

        # Separador visual
        ttk.Separator(right_frame, orient="vertical").pack(fill="y", pady=5)

        # Botones de control en el panel derecho
        controls_label = ttk.Label(right_frame, text="Controles", 
                                 font=("Arial", 12, "bold"))
        controls_label.pack(pady=20)

        self.btn_color = ttk.Button(right_frame, text="Cambiar Color de Fuente",
                                  command=self.choose_font_color)
        self.btn_color.pack(pady=10, padx=20, fill="x")
        
        self.btn_font = ttk.Button(right_frame, text="Cambiar Fuente",
                                 command=self.choose_font)
        self.btn_font.pack(pady=10, padx=20, fill="x")
        
        self.btn_save = ttk.Button(right_frame, text="Guardar Calendario",
                                 command=self.save_calendar)
        self.btn_save.pack(pady=10, padx=20, fill="x")

        # Agregar diccionario para días festivos
        self.holidays = {}  # formato: {(año, mes, día): True}
        self.marking_holiday = False  # Estado para marcar festivos

        self.btn_mark_holiday = ttk.Button(right_frame, 
                                         text="Marcar Festivo",
                                         command=self.toggle_mark_holiday)
        self.btn_mark_holiday.pack(pady=10, padx=20, fill="x")

        self.btn_save_holidays = ttk.Button(right_frame, 
                                          text="Guardar Cambios",
                                          command=self.save_holidays,
                                          state="disabled")
        self.btn_save_holidays.pack(pady=10, padx=20, fill="x")

        # Configurar tamaño inicial de la ventana
        width = 1300
        height = 700
        x = (self.screen_width - width) // 2
        y = (self.screen_height - height) // 2
        root.geometry(f"{width}x{height}+{x}+{y}")

        # Agregar evento de redimensionamiento
        self.root.bind('<Configure>', self.on_resize)

        # Agregar binding para clicks en el canvas
        self.canvas.bind("<Button-1>", self.canvas_click)

        self.day_cells = {}  # Nuevo diccionario para mapear celdas

        self.update_calendar()

    def on_resize(self, event):
        # Ignorar eventos de widgets hijo
        if event.widget != self.root:
            return
            
        # Obtener nuevo tamaño de ventana con márgenes
        width = min(event.width - 40, self.max_width)
        height = min(event.height - 150, self.max_height)
        
        # Ajustar tamaño mínimo
        width = max(self.min_width, width)
        height = max(self.min_height, height)
        
        if self.view_mode == "year":
            # Mantener proporción 4:3 para vista anual
            if width/height > 4/3:
                width = int(height * 4/3)
            else:
                height = int(width * 3/4)
        else:
            # Para vista mensual, mantener proporción cuadrada
            size = min(width, height)
            width = size
            height = size
            
        self.canvas_width = width
        self.canvas_height = height
        self.canvas.config(width=width, height=height)
        self.update_calendar()

    def toggle_view(self):
        self.view_mode = "year" if self.view_mode == "month" else "month"
        
        # Actualizar texto del botón
        self.view_btn.config(text="Ver meses" if self.view_mode == "year" else "Ver año")
        
        # Ajustar dimensiones según la vista
        if self.view_mode == "year":
            new_width = min(1600, self.max_width)
            new_height = min(1000, self.max_height)
        else:
            new_width = 1300
            new_height = 700
            
        # Centrar la ventana
        x = (self.screen_width - new_width) // 2
        y = (self.screen_height - new_height) // 2
        self.root.geometry(f"{new_width}x{new_height}+{x}+{y}")
        
        self.update_calendar()

    def prev_month(self):
        if self.month > 1:
            self.month -= 1
        else:
            self.month = 12
            self.year -= 1
        self.update_calendar()

    def next_month(self):
        if self.month < 12:
            self.month += 1
        else:
            self.month = 1
            self.year += 1
        self.update_calendar()

    def update_calendar(self):
        self.canvas.delete("all")
        
        # Calcular el área disponible
        canvas_padding = 20
        available_width = self.canvas_width - (canvas_padding * 2)
        available_height = self.canvas_height - (canvas_padding * 2)
        
        if self.view_mode == "month":
            self.draw_month(self.month, canvas_padding, canvas_padding, 
                          available_width, available_height)
        else:
            self.draw_year()
        
        # Actualizar la región scrollable del canvas directamente
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def draw_year(self):
        # Calcular dimensiones para la cuadrícula de meses
        padding = max(20, int(self.canvas_width * 0.02))
        title_height = max(40, int(self.canvas_height * 0.06))
        
        # Usar proporción del espacio disponible
        content_width = self.canvas_width * 0.95
        content_height = (self.canvas_height - title_height) * 0.95
        
        # Centrar todo el contenido
        start_x = (self.canvas_width - content_width) // 2
        start_y = title_height + (self.canvas_height - title_height - content_height) // 2
        
        # Ajustar dimensiones de los meses
        month_width = (content_width - (padding * 3)) // 4
        month_height = (content_height - (padding * 2)) // 3
        
        # Dibujar título del año
        self.canvas.create_text(self.canvas_width//2, padding + title_height//2,
                              text=f"Calendario {self.year} - Colombia",
                              font=(self.font_family, self.font_size + 6, 'bold'))
        
        # Guardar tamaño de fuente original y ajustar para vista anual
        original_font_size = self.font_size
        self.font_size = max(8, original_font_size // 2)
        
        # Dibujar grid de meses
        for i in range(12):
            row = i // 4
            col = i % 4
            x = start_x + (col * (month_width + padding))
            y = start_y + (row * (month_height + padding))
            
            # Agregar borde alrededor de cada mes
            self.canvas.create_rectangle(x, y, 
                                      x + month_width, 
                                      y + month_height,
                                      outline="gray")
            
            # Dibujar el mes
            self.draw_month(i + 1, x + 5, y + 5, 
                          month_width - 10, month_height - 10)
        
        self.font_size = original_font_size

    def draw_month(self, month, start_x, start_y, width, height):
        # Calcular el área efectiva de dibujo con mejor centrado
        calendar_width = min(width, height * 1.2)
        calendar_height = min(height, calendar_width * 0.9)
        
        # Centrar en el canvas
        x_offset = start_x + (width - calendar_width) // 2
        y_offset = start_y + (height - calendar_height) // 2
        
        # Ajustar dimensiones de celdas
        cell_width = calendar_width // 7
        cell_height = (calendar_height - 60) // 7  # 60 para título y días
        
        # Dibujar fondo del calendario (opcional)
        self.canvas.create_rectangle(x_offset, y_offset,
                                   x_offset + calendar_width,
                                   y_offset + calendar_height,
                                   fill='white', outline='gray')
        
        # Nombres de los días de la semana
        days = ["Lu", "Ma", "Mi", "Ju", "Vi", "Sa", "Do"]
        
        # Título del mes centrado
        month_name = self.meses[month]
        self.canvas.create_text(x_offset + calendar_width/2, y_offset + 10,
                              text=f"{month_name}",
                              font=(self.font_family, self.font_size, 'bold'))
        
        # Dibujar encabezados centrados
        for i, day in enumerate(days):
            x = x_offset + i * cell_width
            y = y_offset + 30
            self.canvas.create_rectangle(x, y, x + cell_width, y + cell_height)
            self.canvas.create_text(x + cell_width/2, y + cell_height/2,
                                  text=day,
                                  font=(self.font_family, self.font_size),
                                  fill=self.font_color)

        # Obtener calendario del mes
        cal = calendar.monthcalendar(self.year, month)
        if month == 1:  # Ajuste especial para enero
            new_cal = []
            first_week = [0] * self.first_day_offset + cal[0][self.first_day_offset:]
            new_cal.append(first_week)
            new_cal.extend(cal[1:])
            cal = new_cal
        
        # Limpiar el mapeo de celdas anterior
        self.day_cells.clear()
        
        # Dibujar días centrados
        for week_num, week in enumerate(cal):
            for day_num, day in enumerate(week):
                if day != 0:
                    x = x_offset + day_num * cell_width
                    y = y_offset + (week_num + 1) * cell_height + 30
                    
                    # Crear rectángulo para el día y guardar su ID
                    is_holiday = (self.year, month, day) in self.holidays
                    rect_id = self.canvas.create_rectangle(
                        x, y, 
                        x + cell_width, 
                        y + cell_height,
                        fill='cyan' if is_holiday else 'white',
                        outline='gray',
                        tags=f"day_{day}"
                    )
                    
                    # Dibujar el número del día
                    text_color = "red" if day_num in [5, 6] else self.font_color
                    text_id = self.canvas.create_text(
                        x + cell_width/2,
                        y + cell_height/2,
                        text=str(day),
                        font=(self.font_family, self.font_size),
                        fill=text_color,
                        tags=f"text_{day}"
                    )
                    
                    # Guardar la información de la celda
                    self.day_cells[day] = {
                        'rect_id': rect_id,
                        'text_id': text_id,
                        'coords': (x, y, x + cell_width, y + cell_height)
                    }

    def choose_font_color(self):
        color = colorchooser.askcolor()[1]
        if color:
            self.font_color = color
            self.update_calendar()

    def choose_font(self):
        font_window = tk.Toplevel(self.root)
        font_window.title("Seleccionar Fuente")

        font_family_label = tk.Label(font_window, text="Familia de la Fuente:")
        font_family_label.pack()

        self.font_family_entry = tk.Entry(font_window)
        self.font_family_entry.insert(0, self.font_family)
        self.font_family_entry.pack()

        font_size_label = tk.Label(font_window, text="Tamaño de la Fuente:")
        font_size_label.pack()

        self.font_size_entry = tk.Entry(font_window)
        self.font_size_entry.insert(0, self.font_size)
        self.font_size_entry.pack()

        apply_button = tk.Button(font_window, text="Aplicar", command=self.apply_font)
        apply_button.pack(pady=10)

    def apply_font(self):
        self.font_family = self.font_family_entry.get()
        self.font_size = int(self.font_size_entry.get())
        self.update_calendar()

    def save_calendar(self):
        file_path = filedialog.asksaveasfilename(defaultextension=".png",
                                                filetypes=[("PNG files", "*.png"), ("All files", "*.*")])
        if file_path:
            # Crear una imagen del calendario
            img = Image.new("RGB", (self.canvas_width, self.canvas_height), "white")
            draw = ImageDraw.Draw(img)
            
            # Copiar el contenido del canvas a la imagen
            self.canvas.update()
            self.canvas.postscript(file="temp.eps")
            temp_img = Image.open("temp.eps")
            temp_img.save(file_path)
            import os
            os.remove("temp.eps")

    def toggle_mark_holiday(self):
        self.marking_holiday = not self.marking_holiday
        if self.marking_holiday:
            self.btn_mark_holiday.configure(text="Cancelar Marcado")
            self.canvas.configure(cursor="cross")
            # Resaltar celdas al pasar el mouse
            self.canvas.bind("<Motion>", self.highlight_cell)
        else:
            self.btn_mark_holiday.configure(text="Marcar Festivo")
            self.canvas.configure(cursor="")
            # Eliminar resaltado
            self.canvas.unbind("<Motion>")
        self.update_calendar()

    def save_holidays(self):
        self.btn_save_holidays.configure(state="disabled")
        self.marking_holiday = False
        self.btn_mark_holiday.configure(text="Marcar Festivo")
        self.canvas.configure(cursor="")
        self.update_calendar()

    def canvas_click(self, event):
        if not self.marking_holiday or self.view_mode == "year":
            return

        x, y = event.x, event.y
        
        # Buscar qué celda fue clickeada
        for day, cell_info in self.day_cells.items():
            x1, y1, x2, y2 = cell_info['coords']
            if x1 <= x <= x2 and y1 <= y <= y2:
                holiday_key = (self.year, self.month, day)
                
                if holiday_key in self.holidays:
                    del self.holidays[holiday_key]
                    self.canvas.itemconfig(cell_info['rect_id'], fill="white")
                else:
                    self.holidays[holiday_key] = True
                    self.canvas.itemconfig(cell_info['rect_id'], fill="cyan")
                
                self.btn_save_holidays.configure(state="normal")
                break

    def highlight_cell(self, event):
        if not self.marking_holiday:
            return
            
        x, y = event.x, event.y
        found = False
        
        # Restaurar todos los bordes primero
        for cell_info in self.day_cells.values():
            self.canvas.itemconfig(cell_info['rect_id'], width=1)
        
        # Resaltar la celda bajo el cursor
        for day, cell_info in self.day_cells.items():
            x1, y1, x2, y2 = cell_info['coords']
            if x1 <= x <= x2 and y1 <= y <= y2:
                self.canvas.itemconfig(cell_info['rect_id'], width=2)
                found = True
                break

if __name__ == "__main__":
    root = tk.Tk()
    app = CalendarioApp(root)
    root.mainloop()