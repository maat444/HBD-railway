import os
from tkinter import Tk, Button, Label, filedialog, messagebox, ttk, Frame
from docx2pdf import convert
from fpdf import FPDF
import sys

class TextToPDFConverter:
    def __init__(self, root):
        self.root = root
        self.root.title("Conversor de Texto/Word a PDF")
        self.root.geometry("500x300")
        
        # Crear frame principal
        main_frame = Frame(root)
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Título
        self.title_label = Label(main_frame, 
                               text="Conversor de Archivos a PDF",
                               font=("Arial", 14, "bold"))
        self.title_label.pack(pady=10)

        # Área de estado
        self.status_label = Label(main_frame, 
                                text="Selecciona un archivo para convertir",
                                font=("Arial", 10))
        self.status_label.pack(pady=10)

        # Frame para botones
        button_frame = Frame(main_frame)
        button_frame.pack(pady=20)

        # Botones con estilo
        style = ttk.Style()
        style.configure('Custom.TButton', padding=5)

        self.btn_select = ttk.Button(button_frame, 
                                   text="Seleccionar Archivo",
                                   style='Custom.TButton',
                                   command=self.select_file)
        self.btn_select.pack(side='left', padx=5)

        self.btn_convert = ttk.Button(button_frame,
                                    text="Convertir a PDF",
                                    style='Custom.TButton',
                                    command=self.convert_file,
                                    state="disabled")
        self.btn_convert.pack(side='left', padx=5)

        # Barra de progreso
        self.progress = ttk.Progressbar(main_frame, 
                                      orient='horizontal',
                                      length=300,
                                      mode='determinate')
        self.progress.pack(pady=20)

        self.file_path = ""

    def select_file(self):
        try:
            self.file_path = filedialog.askopenfilename(
                title="Selecciona un archivo",
                filetypes=[
                    ("Archivos compatibles", "*.txt *.docx"),
                    ("Archivos de Texto", "*.txt"),
                    ("Archivos de Word", "*.docx")
                ]
            )
            if self.file_path:
                filename = os.path.basename(self.file_path)
                self.status_label.config(
                    text=f"Archivo seleccionado: {filename}",
                    fg="green"
                )
                self.btn_convert.config(state="normal")
                self.progress['value'] = 0
        except Exception as e:
            self.show_error("Error al seleccionar archivo", str(e))

    def convert_file(self):
        if not self.file_path:
            self.show_error("Error", "No se ha seleccionado ningún archivo.")
            return

        try:
            # Sugerir nombre de archivo de salida
            default_name = os.path.splitext(os.path.basename(self.file_path))[0] + ".pdf"
            output_path = filedialog.asksaveasfilename(
                defaultextension=".pdf",
                filetypes=[("Archivos PDF", "*.pdf")],
                title="Guardar PDF como",
                initialfile=default_name
            )
            
            if not output_path:
                return

            self.progress['value'] = 20
            self.root.update_idletasks()

            if self.file_path.endswith(".txt"):
                self.convert_txt_to_pdf(self.file_path, output_path)
            elif self.file_path.endswith(".docx"):
                convert(self.file_path, output_path)

            self.progress['value'] = 100
            messagebox.showinfo("Éxito", 
                              "Archivo convertido exitosamente:\n" + output_path)
            
            # Preguntar si desea abrir el archivo
            if messagebox.askyesno("Abrir archivo", 
                                 "¿Desea abrir el archivo PDF?"):
                os.startfile(output_path)

        except Exception as e:
            self.show_error("Error en la conversión", str(e))
        finally:
            self.btn_convert.config(state="disabled")
            self.file_path = ""
            self.status_label.config(
                text="Selecciona un archivo para convertir",
                fg="black"
            )
            self.progress['value'] = 0

    def convert_txt_to_pdf(self, txt_path, pdf_path):
        try:
            pdf = FPDF()
            pdf.add_page()
            pdf.set_auto_page_break(auto=True, margin=15)
            pdf.set_font("Arial", size=12)
            
            # Intentar diferentes codificaciones
            encodings = ['utf-8', 'latin-1', 'cp1252']
            content = None
            
            for encoding in encodings:
                try:
                    with open(txt_path, "r", encoding=encoding) as file:
                        content = file.readlines()
                    break
                except UnicodeDecodeError:
                    continue

            if content is None:
                raise Exception("No se pudo leer el archivo con ninguna codificación")

            # Procesar el contenido
            self.progress['value'] = 40
            self.root.update_idletasks()
            
            for line in content:
                line = line.strip()
                if line:  # Solo procesar líneas no vacías
                    pdf.cell(0, 10, txt=line, ln=True)
                else:
                    pdf.ln(10)  # Espacio para líneas vacías

            self.progress['value'] = 80
            self.root.update_idletasks()
            
            pdf.output(pdf_path)

        except Exception as e:
            raise Exception(f"Error al convertir archivo de texto: {str(e)}")

    def show_error(self, title, message):
        messagebox.showerror(title, message)
        self.status_label.config(text=message, fg="red")

if __name__ == "__main__":
    root = Tk()
    root.minsize(500, 300)
    app = TextToPDFConverter(root)
    root.mainloop()