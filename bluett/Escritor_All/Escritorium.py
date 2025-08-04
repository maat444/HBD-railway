import tkinter as tk
from tkinter import ttk, messagebox, filedialog, font
from docx import Document
from docx.shared import Pt
import os
from msoffcrypto import OfficeFile
import io
import logging
import traceback
from docx.opc.exceptions import PackageNotFoundError
from zipfile import BadZipFile
import threading
from functools import partial
from dataclasses import dataclass
from typing import List, Dict, Any

# Configurar logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@dataclass
class PaginaVirtual:
    """Representa una página virtual del documento"""
    inicio: str  # Índice de inicio en el texto
    fin: str     # Índice de fin en el texto
    numero: int  # Número de página
    contenido: Dict[str, Any]  # Metadatos de la página

class EditorTexto:
    def __init__(self, root):
        self.root = root
        self.root.title("Escritorium - Editor de Texto")
        # Cambiamos el tamaño de la ventana para una mejor visualización
        self.root.geometry("1024x768")
        
        # Frame principal para contener el área de texto
        self.frame_principal = tk.Frame(self.root, bg='gray90')
        self.frame_principal.pack(expand=True, fill='both', padx=20, pady=20)
        
        # Modificar configuración de página
        self.pagina_config = {
            'ancho_px': int(210 * 3.779528),  # 210mm -> pixels
            'alto_px': int(297 * 3.779528),   # 297mm -> pixels
            'margen_superior': 60,
            'margen_inferior': 60,
            'margen_lateral': 50,
            'lineas_por_pagina': 45,
            'caracteres_por_linea': 80,
            'interlineado': 1.15,
            'padding_interno': 20,
            'altura_pagina': 842,  # Alto A4 en pixels
            'paginas_en_memoria': 3,  # Número de páginas a mantener en memoria
            'buffer_scroll': 1,       # Páginas extra a cargar en cada dirección
        }

        # Lista de páginas virtuales
        self.paginas_virtuales = []
        
        # Índices de páginas actualmente en memoria
        self.paginas_cargadas = set()
        
        # Página actual visible
        self.pagina_actual = 1

        # Frame contenedor principal con scrollbar
        self.frame_contenedor = tk.Frame(self.frame_principal)
        self.frame_contenedor.pack(expand=True, fill='both')

        # Scrollbar principal - Siempre visible
        self.scrollbar = ttk.Scrollbar(self.frame_contenedor)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Frame para hoja A4 con fondo blanco
        self.frame_hoja = tk.Frame(
            self.frame_contenedor,
            bg='white',
            width=self.pagina_config['ancho_px'],
            height=self.pagina_config['alto_px']
        )
        self.frame_hoja.pack(side=tk.LEFT, expand=True, padx=20, pady=20)
        self.frame_hoja.pack_propagate(False)

        # Área de texto principal
        self.texto = tk.Text(
            self.frame_hoja,
            wrap=tk.WORD,
            width=self.pagina_config['caracteres_por_linea'],
            height=self.pagina_config['lineas_por_pagina'],
            font=('Times New Roman', 12),
            bd=0,
            padx=self.pagina_config['margen_lateral'],
            pady=self.pagina_config['margen_superior'],
            spacing1=2,
            spacing2=self.pagina_config['interlineado'],
            spacing3=2,
            yscrollcommand=self.scrollbar.set  # Conectar con scrollbar
        )
        self.texto.pack(expand=True, fill='both')
        
        # Configurar scrollbar
        self.scrollbar.config(command=self.texto.yview)
        
        # Asegurar que el scrollbar siempre esté activo
        self.texto.configure(setgrid=True)

        # Frame para numeración de página
        self.frame_numeracion = tk.Frame(self.frame_contenedor, bg='white')
        self.frame_numeracion.pack(side=tk.BOTTOM, fill=tk.X, pady=5)
        
        # Etiqueta de página
        self.numero_pagina = tk.Label(
            self.frame_numeracion,
            text="Página 1",
            bg='white',
            font=('Times New Roman', 10, 'bold')
        )
        self.numero_pagina.pack(pady=5)
        
        # Configurar eventos de paginación
        self.texto.bind('<KeyRelease>', self.actualizar_paginacion)
        self.texto.bind('<Button-1>', self.actualizar_paginacion)
        self.scrollbar.bind('<Button-1>', self.actualizar_paginacion)

        # Crear barra de herramientas y menús
        self.crear_barra_herramientas()
        # Reemplazar crear_menus() con la creación directa del menú
        
        # Crear barra de menú
        self.menu_bar = tk.Menu(self.root)
        self.root.config(menu=self.menu_bar)
        
        # Menú Archivo
        self.archivo_menu = tk.Menu(self.menu_bar, tearoff=0)
        self.menu_bar.add_cascade(label="Archivo", menu=self.archivo_menu)
        self.archivo_menu.add_command(label="Nuevo", command=self.nuevo_archivo)
        self.archivo_menu.add_command(label="Abrir", command=self.abrir_archivo)
        self.archivo_menu.add_command(label="Guardar como TXT", command=lambda: self.guardar_archivo('txt'))
        self.archivo_menu.add_command(label="Guardar como DOCX", command=lambda: self.guardar_archivo('docx'))
        self.archivo_menu.add_separator()
        self.archivo_menu.add_command(label="Salir", command=self.root.quit)
        
        # Menú Edición
        self.edicion_menu = tk.Menu(self.menu_bar, tearoff=0)
        self.menu_bar.add_cascade(label="Edición", menu=self.edicion_menu)
        self.edicion_menu.add_command(label="Cortar", command=lambda: self.texto.event_generate("<<Cut>>"))
        self.edicion_menu.add_command(label="Copiar", command=lambda: self.texto.event_generate("<<Copy>>"))
        self.edicion_menu.add_command(label="Pegar", command=lambda: self.texto.event_generate("<<Paste>>"))
        
        # Menú Formato
        self.formato_menu = tk.Menu(self.menu_bar, tearoff=0)
        self.menu_bar.add_cascade(label="Formato", menu=self.formato_menu)
        self.formato_menu.add_command(label="Aumentar fuente", command=lambda: self.cambiar_tamano_fuente(+2))
        self.formato_menu.add_command(label="Disminuir fuente", command=lambda: self.cambiar_tamano_fuente(-2))
        self.formato_menu.add_separator()
        self.formato_menu.add_command(label="Alinear izquierda", command=lambda: self.alinear('left'))
        self.formato_menu.add_command(label="Centrar", command=lambda: self.alinear('center'))
        self.formato_menu.add_command(label="Alinear derecha", command=lambda: self.alinear('right'))
        self.formato_menu.add_command(label="Justificar", command=lambda: self.alinear('justify'))

    def crear_barra_herramientas(self):
        toolbar = ttk.Frame(self.frame_principal)
        toolbar.pack(side=tk.TOP, fill=tk.X, pady=(0, 5))
        
        # Botones de formato
        ttk.Button(toolbar, text="A+", width=3, command=lambda: self.cambiar_tamano_fuente(+2)).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="A-", width=3, command=lambda: self.cambiar_tamano_fuente(-2)).pack(side=tk.LEFT, padx=2)
        
        # Botones de alineación
        ttk.Button(toolbar, text="←", width=3, command=lambda: self.alinear('left')).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="↔", width=3, command=lambda: self.alinear('center')).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="→", width=3, command=lambda: self.alinear('right')).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="↔↔", width=3, command=lambda: self.alinear('justify')).pack(side=tk.LEFT, padx=2)

    def cambiar_tamano_fuente(self, delta):
        try:
            # Obtener selección actual
            if not self.texto.tag_ranges(tk.SEL):
                return
            
            # Obtener la fuente actual del texto seleccionado
            current_tags = self.texto.tag_names("sel.first")
            current_font = self.texto.tag_cget(current_tags[0], 'font') if current_tags else self.texto['font']
            
            if isinstance(current_font, str):
                current_font = font.Font(font=current_font)
            
            # Cambiar tamaño
            new_size = current_font.actual()['size'] + delta
            if new_size < 8:  # Tamaño mínimo
                new_size = 8
            
            # Aplicar nueva fuente
            new_font = font.Font(family=current_font.actual()['family'], size=new_size)
            self.texto.tag_add("tamano", "sel.first", "sel.last")
            self.texto.tag_config("tamano", font=new_font)
        except:
            pass

    def alinear(self, alineacion):
        try:
            # Obtener líneas seleccionadas
            if not self.texto.tag_ranges(tk.SEL):
                # Si no hay selección, aplicar a la línea actual
                linea_actual = self.texto.index("insert").split('.')[0]
                inicio = f"{linea_actual}.0"
                final = f"{int(linea_actual) + 1}.0"
            else:
                inicio = self.texto.index("sel.first linestart")
                final = self.texto.index("sel.last lineend + 1c")
            
            # Eliminar tags de alineación existentes
            for tag in ['left', 'center', 'right', 'justify']:
                self.texto.tag_remove(tag, inicio, final)
            
            # Aplicar nueva alineación
            self.texto.tag_add(alineacion, inicio, final)
            self.texto.tag_config(alineacion, justify=alineacion)
        except:
            pass

    def nuevo_archivo(self):
        self.texto.delete(1.0, tk.END)
        
    def abrir_archivo(self):
        try:
            file = filedialog.askopenfile(
                defaultextension=".txt",
                filetypes=[
                    ("Archivos Word", "*.docx"),
                    ("Archivos de texto", "*.txt"),
                    ("Todos los archivos", "*.*")
                ])
            
            if file:
                filepath = file.name
                file.close()
                logger.info(f"Intentando abrir archivo: {filepath}")
                
                if filepath.endswith('.docx'):
                    self.abrir_archivo_word(filepath)
                else:
                    self._abrir_archivo_texto(filepath)
        except Exception as e:
            logger.error(f"Error al abrir archivo: {str(e)}")
            logger.debug(f"Traceback completo:\n{traceback.format_exc()}")
            messagebox.showerror("Error", f"No se pudo abrir el archivo: {str(e)}")

    def _abrir_archivo_texto(self, filepath):
        try:
            self.texto.delete(1.0, tk.END)
            
            with open(filepath, 'r', encoding='utf-8') as file:
                contenido = file.readlines()
                
            # Procesar el contenido preservando formato
            ultimo_era_vacio = False
            for linea in contenido:
                # Detectar líneas vacías consecutivas para preservar espaciado
                if not linea.strip():
                    if not ultimo_era_vacio:
                        self.texto.insert(tk.END, '\n')
                    ultimo_era_vacio = True
                else:
                    self.texto.insert(tk.END, linea)
                    ultimo_era_vacio = False
            
            self.texto.update_idletasks()
            logger.debug(f"Archivo de texto leído preservando formato: {filepath}")
        except UnicodeDecodeError:
            try:
                with open(filepath, 'r', encoding='latin-1') as file:
                    contenido = file.readlines()
                    self._procesar_contenido_preservando_formato(contenido)
            except Exception as e:
                raise Exception(f"Error de codificación: {str(e)}")

    def solicitar_password(self):
        # Crear una ventana de diálogo para la contraseña
        dialog = tk.Toplevel(self.root)
        dialog.title("Archivo Protegido")
        dialog.geometry("300x100")
        dialog.transient(self.root)
        dialog.grab_set()

        tk.Label(dialog, text="Este archivo está protegido.\nIntroduce la contraseña:").pack(pady=5)
        password_var = tk.StringVar()
        entry = ttk.Entry(dialog, show="*", textvariable=password_var)
        entry.pack(pady=5)

        result = {"password": None}

        def aceptar():
            result["password"] = password_var.get()
            dialog.destroy()

        ttk.Button(dialog, text="Aceptar", command=aceptar).pack(pady=5)
        
        dialog.wait_window()
        return result["password"]

    def abrir_archivo_word(self, filepath):
        logger.info(f"Intentando abrir archivo Word: {filepath}")
        
        # Verificar si el archivo existe
        if not os.path.exists(filepath):
            error_msg = f"El archivo no existe: {filepath}"
            logger.error(error_msg)
            messagebox.showerror("Error", error_msg)
            return

        # Verificar si es un archivo válido
        if not os.path.isfile(filepath):
            error_msg = f"La ruta no corresponde a un archivo: {filepath}"
            logger.error(error_msg)
            messagebox.showerror("Error", error_msg)
            return

        try:
            # Intentar detectar si el archivo está encriptado antes de abrirlo
            with open(filepath, 'rb') as file:
                try:
                    OfficeFile(file)
                    logger.info("Archivo Word detectado como encriptado")
                    self._manejar_archivo_protegido(filepath)
                    return
                except Exception:
                    # Si no es un archivo encriptado, continuar normalmente
                    logger.info("Archivo Word no está encriptado")
                    pass

            # Intentar abrir como documento normal
            self._abrir_documento_word(filepath)
            
        except (PackageNotFoundError, BadZipFile) as e:
            error_msg = ("El archivo parece estar dañado o no es un documento Word válido.\n"
                        "Intente abrirlo primero en Microsoft Word y guardarlo nuevamente.")
            logger.error(f"Error de formato de archivo: {str(e)}")
            messagebox.showerror("Error de formato", error_msg)
        except Exception as e:
            error_msg = str(e).lower()
            logger.error(f"Error al abrir archivo Word: {error_msg}")
            
            if "encrypted" in error_msg or "password" in error_msg:
                logger.info("Archivo Word protegido detectado")
                self._manejar_archivo_protegido(filepath)
            else:
                error_detallado = (f"Error al abrir el archivo Word:\n{str(e)}\n\n"
                                 "Detalles técnicos en la consola.")
                logger.error(f"Error detallado:\n{traceback.format_exc()}")
                messagebox.showerror("Error", error_detallado)

    def _manejar_archivo_protegido(self, filepath):
        intentos = 0
        max_intentos = 3
        
        while intentos < max_intentos:
            password = self.solicitar_password()
            if password is None:  # Usuario canceló
                logger.info("Usuario canceló la entrada de contraseña")
                break
                
            try:
                logger.debug(f"Intento {intentos + 1} de abrir archivo protegido")
                self._abrir_documento_word_protegido(filepath, password)
                logger.info("Archivo protegido abierto exitosamente")
                return
            except Exception as e:
                intentos += 1
                logger.error(f"Error al abrir archivo protegido: {str(e)}")
                if intentos < max_intentos:
                    messagebox.showerror("Error", "Contraseña incorrecta. Por favor, intente nuevamente.")
                else:
                    messagebox.showerror("Error", "Número máximo de intentos alcanzado.")

    def _abrir_documento_word(self, filepath):
        try:
            doc = Document(filepath)
            self.texto.delete(1.0, tk.END)
            
            for paragraph in doc.paragraphs:
                # Preservar formato del párrafo
                if paragraph.style.name.startswith('Heading'):
                    # Es un encabezado
                    self.texto.insert(tk.END, paragraph.text + '\n', 'heading')
                else:
                    # Procesar párrafo normal
                    if not paragraph.text.strip():
                        # Párrafo vacío - preservar espaciado
                        self.texto.insert(tk.END, '\n')
                    else:
                        # Preservar alineación original
                        alineacion = self._obtener_alineacion_word(paragraph)
                        self.texto.insert(tk.END, paragraph.text + '\n', alineacion)
                
                # Preservar espaciado después del párrafo
                if paragraph.paragraph_format.space_after:
                    self.texto.insert(tk.END, '\n')
            
            self.texto.update_idletasks()
            logger.info("Documento Word cargado preservando formato")
            
        except Exception as e:
            logger.error(f"Error al abrir documento Word: {str(e)}")
            raise

    def _obtener_alineacion_word(self, paragraph):
        """Obtiene la alineación del párrafo de Word"""
        if paragraph.alignment == 1:  # WD_ALIGN_PARAGRAPH.CENTER
            return 'center'
        elif paragraph.alignment == 2:  # WD_ALIGN_PARAGRAPH.RIGHT
            return 'right'
        elif paragraph.alignment == 3:  # WD_ALIGN_PARAGRAPH.JUSTIFY
            return 'justify'
        return 'left'  # Default

    def _abrir_documento_word_protegido(self, filepath, password):
        try:
            temp_buffer = io.BytesIO()
            
            with open(filepath, 'rb') as file:
                enc_doc = OfficeFile(file)
                try:
                    enc_doc.load_key(password)
                except Exception as e:
                    logger.error(f"Error al cargar la contraseña: {str(e)}")
                    raise Exception("Contraseña inválida")
                
                try:
                    enc_doc.decrypt(temp_buffer)
                except Exception as e:
                    logger.error(f"Error al desencriptar: {str(e)}")
                    raise Exception("Error al desencriptar el archivo")
            
            temp_buffer.seek(0)
            
            try:
                doc = Document(temp_buffer)
                texto_completo = []
                for paragraph in doc.paragraphs:
                    texto_completo.append(paragraph.text)
                
                self.texto.delete(1.0, tk.END)
                self.texto.insert(1.0, '\n'.join(texto_completo))
                logger.info("Documento protegido cargado exitosamente")
            except Exception as e:
                logger.error(f"Error al procesar documento desencriptado: {str(e)}")
                raise Exception("Error al procesar el documento")
                
        except Exception as e:
            logger.error(f"Error en _abrir_documento_word_protegido: {str(e)}")
            raise

    def guardar_archivo(self, formato='txt'):
        filetypes = [("Archivos de texto", "*.txt")] if formato == 'txt' else [("Archivos Word", "*.docx")]
        file = filedialog.asksaveasfile(
            defaultextension=f".{formato}",
            filetypes=filetypes
        )
        
        if file:
            filepath = file.name
            file.close()
            
            try:
                if formato == 'docx':
                    self.guardar_como_word(filepath)
                else:
                    with open(filepath, 'w', encoding='utf-8') as file:
                        texto = self.texto.get(1.0, tk.END)
                        file.write(texto)
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo guardar el archivo: {str(e)}")

    def guardar_como_word(self, filepath):
        try:
            doc = Document()
            contenido = self.texto.get(1.0, tk.END).split('\n')
            
            for parrafo in contenido:
                if parrafo.strip():  # Evitar párrafos vacíos
                    p = doc.add_paragraph(parrafo)
                    
            doc.save(filepath)
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar como Word: {str(e)}")

    def _on_mousewheel(self, event):
        """Manejo mejorado del scroll con la rueda del mouse"""
        if event.delta:
            self.texto.yview_scroll(int(-1 * (event.delta / 120)), "units")
        return "break"

    def actualizar_vista(self, *args):
        """Actualizar vista con paginación virtual"""
        try:
            indice_actual = self.texto.index("@0,0")
            linea_actual = int(float(indice_actual))
            
            # Calcular página actual
            self.pagina_actual = (linea_actual // self.pagina_config['lineas_por_pagina']) + 1
            
            # Cargar páginas necesarias
            self._cargar_pagina(self.pagina_actual)
            for i in range(1, self.pagina_config['buffer_scroll'] + 1):
                self._cargar_pagina(self.pagina_actual - i)
                self._cargar_pagina(self.pagina_actual + i)
            
            # Descargar páginas innecesarias
            self._descargar_paginas_lejanas()
            
            # Actualizar información visual
            self.actualizar_pagina()
            
        except Exception as e:
            logger.error(f"Error en actualizar_vista: {str(e)}")

    def actualizar_scrollbar(self, *args):
        """Actualizar scrollbar de manera eficiente"""
        self.scrollbar_y.set(*args)
        if not self.actualizando_titulo:
            self.actualizar_titulo_debounced()

    def scroll_optimizado(self, event):
        """Scroll suave y eficiente"""
        if event.delta:
            unidades = -1 if event.delta > 0 else 1
            self.texto.yview_scroll(unidades, "units")
            self.actualizar_titulo_debounced()
        return "break"

    def scroll_pagina(self, direccion):
        """Scroll por páginas optimizado"""
        self.texto.yview_scroll(direccion, "pages")
        self.actualizar_titulo_debounced()
        return "break"

    def actualizar_titulo_debounced(self, event=None):
        """Actualizar título con debounce para evitar sobrecarga"""
        if self.timer_titulo:
            self.root.after_cancel(self.timer_titulo)
        self.timer_titulo = self.root.after(100, self.actualizar_titulo)

    def actualizar_titulo(self):
        """Actualizar título con información de página actual"""
        try:
            self.actualizando_titulo = True
            indice_actual = self.texto.index("@0,0")
            linea_actual = int(float(indice_actual))
            total_lineas = int(self.texto.index("end-1c").split('.')[0])
            
            # Calcular página actual y total
            pagina_actual = (linea_actual // self.pagina_config['lineas_por_pagina']) + 1
            total_paginas = (total_lineas // self.pagina_config['lineas_por_pagina']) + 1
            
            # Actualizar título con información de página
            self.root.title(f"Escritorium - Página {pagina_actual} de {total_paginas}")
        finally:
            self.actualizando_titulo = False

    def actualizar_pagina(self):
        """Actualizar número de página basado en dimensiones A4"""
        try:
            inicio_visible = self.texto.index("@0,0")
            linea_actual = int(float(inicio_visible))
            
            # Calcular página actual basado en líneas por página A4
            self.pagina_actual = (linea_actual // self.pagina_config['lineas_por_pagina']) + 1
            
            # Calcular total de páginas
            total_lineas = int(self.texto.index("end-1c").split('.')[0])
            self.total_paginas = (total_lineas // self.pagina_config['lineas_por_pagina']) + 1
            
            # Actualizar etiqueta de página
            self.numero_pagina.config(
                text=f"Página {self.pagina_actual} de {self.total_paginas}"
            )
            
            # Actualizar separadores visuales
            self.texto.tag_remove('separador', '1.0', tk.END)
            for i in range(1, self.total_paginas):
                pos = f"{i * self.pagina_config['lineas_por_pagina']}.0"
                self.texto.tag_add('separador', pos)
                
        except Exception as e:
            logger.error(f"Error al actualizar página: {str(e)}")

    def configurar_tags(self):
        """Configurar estilos para separadores de página y otros elementos"""
        # Configurar el tag para separadores de página
        self.texto.tag_configure('separador', 
                               spacing3=40,
                               background='#f0f0f0',
                               borderwidth=1,
                               relief='solid')
        
        # Configurar el tag para números de página
        self.texto.tag_configure('numero_pagina', 
                               justify='center',
                               spacing3=20,
                               font=('Times New Roman', 10, 'bold'),
                               foreground='#666666')
        
        # Estilo para el scrollbar
        style = ttk.Style()
        style.configure('Vertical.TScrollbar', 
                       background='white',
                       troughcolor='#f0f0f0',
                       width=10)
        
        # Añadir tags para formatos de texto
        self.texto.tag_configure('heading', 
                               font=('Times New Roman', 14, 'bold'),
                               spacing1=10,
                               spacing3=5)
        
        # Tags para alineación
        for align in ['left', 'center', 'right', 'justify']:
            self.texto.tag_configure(align, justify=align)

    def _procesar_texto_por_paginas(self, texto):
        """Procesar texto añadiendo separadores de página"""
        lineas = texto.split('\n')
        texto_paginado = []
        lineas_en_pagina = 0
        
        while linea_actual < len(lineas):
            inicio = f"{linea_actual + 1}.0"
            lineas_pagina = 0
            
            while (lineas_pagina < self.pagina_config['lineas_por_pagina'] and 
                   linea_actual < len(lineas)):
                linea = lineas[linea_actual]
                lineas_necesarias = 1 + (len(linea) // self.pagina_config['caracteres_por_linea'])
                
                if lineas_pagina + lineas_necesarias > self.pagina_config['lineas_por_pagina']:
                    break
                    
                lineas_pagina += lineas_necesarias
                linea_actual += 1
            
            fin = f"{linea_actual}.end"
            self.paginas_virtuales.append(PaginaVirtual(
                inicio=inicio,
                fin=fin,
                numero=pagina_actual,
                contenido={'cargada': False}
            ))
            pagina_actual += 1

    def marcar_separadores_pagina(self):
        """Marca visualmente los separadores de página"""
        contenido = self.texto.get("1.0", tk.END)
        inicio = "1.0"
        
        while True:
            inicio = self.texto.search('\f', inicio, tk.END)
            if not inicio:
                break
            
            fin = self.texto.index(f"{inicio}+2c")
            self.texto.tag_add('separador', inicio, fin)
            inicio = fin

    def crear_nueva_pagina(self):
        """Crear una nueva página con su propio frame y área de texto"""
        # Frame para la página
        page_frame = ttk.Frame(
            self.frame_paginas,
            width=self.pagina_config['ancho_px'],
            height=self.pagina_config['altura_pagina']
        )
        page_frame.pack(pady=10)
        page_frame.pack_propagate(False)

        # Área de texto para la página
        texto = tk.Text(
            page_frame,
            wrap=tk.WORD,
            width=self.pagina_config['caracteres_por_linea'],
            height=self.pagina_config['lineas_por_pagina'],
            font=('Times New Roman', 12),
            padx=self.pagina_config['padding_interno'],
            pady=self.pagina_config['padding_interno']
        )
        texto.pack(expand=True, fill='both')

        # Número de página
        num_pagina = len(self.paginas) + 1
        tk.Label(
            page_frame,
            text=f"Página {num_pagina}",
            font=('Times New Roman', 10)
        ).pack(side=tk.BOTTOM, pady=5)

        self.paginas.append({'frame': page_frame, 'texto': texto})
        return texto

    def _configurar_scroll_region(self, event=None):
        """Actualizar región scrollable"""
        self.canvas.configure(scrollregion=self.canvas.bbox('all'))

    def actualizar_paginacion(self, event=None):
        """Actualizar la numeración de página y los separadores visuales"""
        try:
            # Calcular la página actual basado en la posición del cursor
            pos_actual = self.texto.index("@0,0")
            linea_actual = int(float(pos_actual))
            total_lineas = int(self.texto.index("end-1c").split('.')[0])
            
            # Calcular número de página (45 líneas por página)
            pagina_actual = (linea_actual // 45) + 1
            total_paginas = (total_lineas // 45) + 1
            
            # Actualizar etiqueta de página
            self.numero_pagina.config(text=f"Página {pagina_actual} de {total_paginas}")
            
            # Limpiar separadores existentes
            self.texto.tag_remove('separador', '1.0', tk.END)
            
            # Añadir separadores de página
            for i in range(1, total_paginas):
                pos = f"{i * 45}.0"
                self.texto.insert(pos, "\n" + "-"*80 + "\n")
                self.texto.tag_add('separador', f"{float(pos)-1}c", pos)
                
        except Exception as e:
            logger.error(f"Error en actualizar_paginacion: {str(e)}")

    def _inicializar_paginas_virtuales(self):
        """Inicializar la estructura de páginas virtuales"""
        self.paginas_virtuales.clear()
        contenido_total = self.texto.get("1.0", tk.END)
        lineas = contenido_total.split('\n')
        
        pagina_actual = 1
        linea_actual = 0
        
        while linea_actual < len(lineas):
            inicio = f"{linea_actual + 1}.0"
            lineas_pagina = 0
            
            while (lineas_pagina < self.pagina_config['lineas_por_pagina'] and 
                   linea_actual < len(lineas)):
                linea = lineas[linea_actual]
                lineas_necesarias = 1 + (len(linea) // self.pagina_config['caracteres_por_linea'])
                
                if lineas_pagina + lineas_necesarias > self.pagina_config['lineas_por_pagina']:
                    break
                    
                lineas_pagina += lineas_necesarias
                linea_actual += 1
            
            fin = f"{linea_actual}.end"
            self.paginas_virtuales.append(PaginaVirtual(
                inicio=inicio,
                fin=fin,
                numero=pagina_actual,
                contenido={'cargada': False}
            ))
            pagina_actual += 1

    def _cargar_pagina(self, num_pagina: int):
        """Cargar una página específica en memoria"""
        if num_pagina < 1 or num_pagina > len(self.paginas_virtuales):
            return
            
        pagina = self.paginas_virtuales[num_pagina - 1]
        if not pagina.contenido['cargada']:
            contenido = self.texto.get(pagina.inicio, pagina.fin)
            pagina.contenido.update({
                'texto': contenido,
                'cargada': True
            })
            self.paginas_cargadas.add(num_pagina)

    def _descargar_paginas_lejanas(self):
        """Descargar páginas que están lejos de la vista actual"""
        paginas_necesarias = set(range(
            max(1, self.pagina_actual - self.pagina_config['buffer_scroll']),
            min(len(self.paginas_virtuales) + 1, 
                self.pagina_actual + self.pagina_config['buffer_scroll'] + 1)
        ))
        
        for num_pagina in list(self.paginas_cargadas):
            if num_pagina not in paginas_necesarias:
                if num_pagina <= len(self.paginas_virtuales):
                    self.paginas_virtuales[num_pagina - 1].contenido['cargada'] = False
                self.paginas_cargadas.remove(num_pagina)

if __name__ == "__main__":
    root = tk.Tk()
    editor = EditorTexto(root)
    root.mainloop()
