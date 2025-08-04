import tkinter as tk
from tkinter import messagebox
import requests
from urllib.parse import urlparse

class FacebookDownloader:
    def __init__(self, root):
        self.root = root
        self.root.title("Facebook Status Downloader")
        
        self.create_widgets()
    
    def create_widgets(self):
        # Etiqueta de URL
        lbl_url = tk.Label(self.root, text="URL del estado:")
        lbl_url.grid(row=0, column=0, padx=10, pady=10)
        
        # Campo de entrada
        self.entry_url = tk.Entry(self.root, width=50)
        self.entry_url.grid(row=0, column=1, padx=10, pady=10)
        
        # Botón de descarga
        btn_download = tk.Button(self.root, text="Descargar", command=self.download_status)
        btn_download.grid(row=1, column=0, columnspan=2, pady=10)
        
        # Etiqueta de estado
        self.lbl_status = tk.Label(self.root, text="", fg="blue")
        self.lbl_status.grid(row=2, column=0, columnspan=2)
    
    def is_valid_facebook_url(self, url):
        parsed = urlparse(url)
        return 'facebook.com' in parsed.netloc
    
    def download_status(self):
        url = self.entry_url.get()
        
        if not url:
            messagebox.showerror("Error", "Por favor ingresa una URL")
            return
            
        if not self.is_valid_facebook_url(url):
            messagebox.showerror("Error", "URL de Facebook no válida")
            return
            
        self.lbl_status.config(text="Procesando...", fg="blue")
        
        try:
            # Esto es solo un ejemplo - el scraping real requeriría manejo de sesiones
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                # Aquí deberías analizar el contenido real
                # Esto es solo una demostración básica
                self.lbl_status.config(text="Descarga completada", fg="green")
                messagebox.showinfo("Éxito", "Contenido descargado (simulación)")
            else:
                self.lbl_status.config(text="Error en la descarga", fg="red")
                messagebox.showerror("Error", f"No se pudo acceder al contenido. Código: {response.status_code}")
                
        except Exception as e:
            self.lbl_status.config(text="Error", fg="red")
            messagebox.showerror("Error", f"Ocurrió un error: {str(e)}")

if __name__ == "__main__":
    root = tk.Tk()
    app = FacebookDownloader(root)
    root.mainloop()