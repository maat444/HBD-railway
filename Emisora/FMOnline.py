import tkinter as tk
from tkinter import filedialog, messagebox
import pygame
import socket
import threading
import time
import os

# Inicializar pygame para audio
pygame.mixer.init()

class RadioApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Emisora Online Local")
        self.root.geometry("400x500")
        
        # Lista de pistas y estado
        self.playlist = []
        self.is_playing = False
        self.server_thread = None
        self.server_socket = None
        
        # Interfaz gráfica
        self.create_ui()
        
    def create_ui(self):
        # Etiqueta
        tk.Label(self.root, text="Emisora Online", font=("Arial", 16)).pack(pady=10)
        
        # Botón para agregar pistas
        self.add_btn = tk.Button(self.root, text="Agregar Pista", command=self.add_track)
        self.add_btn.pack(pady=5)
        
        # Lista de pistas
        self.track_listbox = tk.Listbox(self.root, height=15, width=50)
        self.track_listbox.pack(pady=10)
        
        # Botones de control
        self.play_btn = tk.Button(self.root, text="Transmitir", command=self.start_streaming)
        self.play_btn.pack(pady=5)
        
        self.stop_btn = tk.Button(self.root, text="Detener", command=self.stop_streaming, state="disabled")
        self.stop_btn.pack(pady=5)
        
        # Estado
        self.status_label = tk.Label(self.root, text="Estado: En espera")
        self.status_label.pack(pady=10)
        
    def add_track(self):
        # Abrir diálogo para seleccionar archivos de audio
        file_path = filedialog.askopenfilename(filetypes=[("Audio Files", "*.wav *.mp3")])
        if file_path:
            self.playlist.append(file_path)
            track_name = os.path.basename(file_path)
            self.track_listbox.insert(tk.END, track_name)
    
    def start_streaming(self):
        if not self.playlist:
            messagebox.showwarning("Advertencia", "Agrega al menos una pista primero")
            return
            
        if not self.is_playing:
            self.is_playing = True
            self.play_btn.config(state="disabled")
            self.stop_btn.config(state="normal")
            self.status_label.config(text="Estado: Transmitiendo...")
            
            # Iniciar servidor de streaming en un hilo separado
            self.server_thread = threading.Thread(target=self.stream_audio)
            self.server_thread.start()
    
    def stop_streaming(self):
        if self.is_playing:
            self.is_playing = False
            self.play_btn.config(state="normal")
            self.stop_btn.config(state="disabled")
            self.status_label.config(text="Estado: En espera")
            
            # Cerrar el socket si está abierto
            if self.server_socket:
                self.server_socket.close()
            pygame.mixer.music.stop()
    
    def stream_audio(self):
        # Configuración básica del servidor de streaming local
        HOST = '127.0.0.1'  # localhost
        PORT = 5000
        
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.bind((HOST, PORT))
        self.server_socket.listen(1)
        
        print(f"Transmitiendo en {HOST}:{PORT} - Conecta un cliente para escuchar")
        
        while self.is_playing:
            try:
                conn, addr = self.server_socket.accept()
                print(f"Cliente conectado: {addr}")
                
                # Reproducir la playlist en bucle
                for track in self.playlist:
                    if not self.is_playing:
                        break
                    pygame.mixer.music.load(track)
                    pygame.mixer.music.play()
                    
                    # Enviar datos de audio al cliente
                    with open(track, 'rb') as f:
                        while self.is_playing:
                            audio_data = f.read(1024)
                            if not audio_data:
                                break
                            conn.send(audio_data)
                    while pygame.mixer.music.get_busy() and self.is_playing:
                        time.sleep(1)
                
                conn.close()
            except Exception as e:
                print(f"Error en transmisión: {e}")
                break
        
        if self.server_socket:
            self.server_socket.close()

    def on_closing(self):
        self.stop_streaming()
        self.root.destroy()

# Iniciar la aplicación
if __name__ == "__main__":
    root = tk.Tk()
    app = RadioApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()