import tkinter as tk
import random

class Tablero:
    def __init__(self, master):
        self.master = master
        self.master.title("Tablero de campos")
        self.canvas = tk.Canvas(self.master, width=800, height=600)
        self.canvas.pack()
        self.dibujar_tablero()
        self.botón = tk.Button(self.master, text="Generar puntos", command=self.generar_puntos)
        self.botón.pack()

    def dibujar_tablero(self):
        self.canvas.delete("all")
        filas = 12
        columnas = 16
        ancho = 800 // columnas
        alto = 600 // filas
        for i in range(filas + 1):
            self.canvas.create_line(0, i * alto, 800, i * alto)
            self.canvas.create_text(10, i * alto + alto // 2, text=str(i + 1))
        for j in range(columnas + 1):
            self.canvas.create_line(j * ancho, 0, j * ancho, 600)
            self.canvas.create_text(j * ancho + ancho // 2, 10, text=str(j + 1))

    def generar_puntos(self):
        self.canvas.delete("oval")  # Borra los puntos anteriores
        columnas = 16
        ancho = 800 // columnas
        filas = 12
        alto = 600 // filas
        for j in range(columnas):
            fila_aleatoria = random.randint(0, filas - 1)
            x = j * ancho + ancho // 2
            y = fila_aleatoria * alto + alto // 2
            self.canvas.create_oval(x - 2, y - 2, x + 2, y + 2, fill="cyan", tag="oval")

root = tk.Tk()
tablero = Tablero(root)
tablero.generar_puntos()  # Genera puntos al inicio
root.mainloop()