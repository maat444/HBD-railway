import tkinter as tk
from tkinter import filedialog, messagebox
import qrcode

class QRCodeGeneratorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Generador de Códigos QR")
        
        # Crear y colocar los elementos en la ventana
        self.label = tk.Label(root, text="Ingrese el enlace URL:")
        self.label.pack(pady=10)
        
        self.entry = tk.Entry(root, width=50)
        self.entry.pack(pady=10)
        
        self.generate_button = tk.Button(root, text="Generar QR", command=self.generate_qr)
        self.generate_button.pack(pady=20)
        
    def generate_qr(self):
        url = self.entry.get()
        
        if not url:
            messagebox.showerror("Error", "Por favor, ingrese un enlace URL.")
            return
        
        # Seleccionar la carpeta donde guardar el código QR
        folder_path = filedialog.askdirectory(title="Seleccione la carpeta para guardar el código QR")
        
        if not folder_path:
            return
        
        # Generar el código QR
        try:
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,
                border=4,
            )
            qr.add_data(url)
            qr.make(fit=True)
            
            img = qr.make_image(fill_color="black", back_color="white")
            
            # Guardar la imagen en la carpeta seleccionada
            file_path = f"{folder_path}/qrcode.png"
            img.save(file_path)
            
            messagebox.showinfo("Éxito", f"Código QR generado y guardado en:\n{file_path}")
        except Exception as e:
            messagebox.showerror("Error", f"Ocurrió un error al generar el código QR:\n{e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = QRCodeGeneratorApp(root)
    root.mainloop()