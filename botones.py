import tkinter as tk

import tkinter as tk
from PIL import ImageTk, Image

# Crear la ventana principal
ventana = tk.Tk()
ventana.iconbitmap("C:/Users/Usuario/Desktop/Two.py/ProGenerate/Genesus.ico")

# Cargar la imagen .ico
imagen_ico = Image.open("C:/Users/Usuario/Desktop/Two.py/ProGenerate/Genesus.ico")
imagen_ico = imagen_ico.resize((32, 32))  # Ajustar el tamaño
foto_ico = ImageTk.PhotoImage(imagen_ico)

# Crear un marco para agrupar los elementos
marco_boton = tk.Frame(ventana)
marco_boton.pack()

# Crear un label para la imagen
label_imagen = tk.Label(marco_boton, image=foto_ico)
label_imagen.pack(side=tk.LEFT)

# Crear el botón con el texto
boton1 = tk.Button(marco_boton, text="Botón REY", bg="#E9967A", fg="#fff", font=("Engravers MT", 16))
boton1.pack(side=tk.LEFT, padx=10, pady=10)

# Crear un marco para agrupar botones
marco_botones = tk.Frame(ventana)
marco_botones.pack()

# Botones en una fila
boton1 = tk.Button(marco_botones, text="Botón 1", bg="#E9967A", fg="#fff", font=("Engravers MT", 16))
boton1.pack(side=tk.LEFT, padx=30, pady=30)
boton2 = tk.Button(marco_botones, text="Botón 2", bg="#E9967A", fg="#fff", font=("Engravers MT", 16))
boton2.pack(side=tk.LEFT, padx=30, pady=30)
boton3 = tk.Button(marco_botones, text="Botón 3", bg="#E9967A", fg="#fff", font=("Engravers MT", 16))
boton3.pack(side=tk.LEFT, padx=30, pady=30)
boton4 = tk.Button(marco_botones, text="Botón 4", bg="#E9967A", fg="#fff", font=("Engravers MT", 16))
boton4.pack(side=tk.LEFT, padx=30, pady=30)

# Otro marco para más botones
marco_botones2 = tk.Frame(ventana)
marco_botones2.pack()

# Botones en una columna
boton5 = tk.Button(marco_botones2, text="Botón 5", bg="#E9967A", fg="#fff", font=("Engravers MT", 16))
boton5.pack(side=tk.LEFT, padx=30, pady=30)
boton6 = tk.Button(marco_botones2, text="Botón 6", bg="#E9967A", fg="#fff", font=("Engravers MT", 16))
boton6.pack(side=tk.LEFT, padx=30, pady=30)
# Botones en una columna
boton7 = tk.Button(marco_botones2, text="Botón 7", bg="#E9967A", fg="#fff", font=("Engravers MT", 16))
boton7.pack(side=tk.LEFT, padx=30, pady=30)
boton8 = tk.Button(marco_botones2, text="Botón 8", bg="#E9967A", fg="#fff", font=("Engravers MT", 16))
boton8.pack(side=tk.LEFT, padx=30, pady=30)

# Botón con tamaño y relleno específicos
boton1 = tk.Button(ventana, text="Botón grande", bg="#E9967A", fg="#fff", width=20, height=3, font=("Engravers MT", 16))
boton1.pack(padx=30, pady=30)

# Botón con fuente más grande
boton2 = tk.Button(ventana, text="Botón con fuente grande", bg="#E9967A", fg="#fff", font=("Engravers MT", 16))
boton2.pack(padx=30, pady=30)

boton9 = tk.Button(ventana, text="Botón 9", bg="#E9967A", fg="#fff", font=("Engravers MT", 16))
boton9.pack(side=tk.LEFT, padx=30, pady=30)

boton10 = tk.Button(ventana, text="Botón 10", bg="#E9967A", fg="#fff", font=("Engravers MT", 16))
boton10.pack(side=tk.LEFT, padx=30, pady=30)

boton11 = tk.Button(ventana, text="Botón 11", bg="#E9967A", fg="#fff", font=("Engravers MT", 16))
boton11.pack(side=tk.LEFT, padx=30, pady=30)

boton12 = tk.Button(ventana, text="Botón 12", bg="#E9967A", fg="#fff", font=("Engravers MT", 16))
boton12.pack(side=tk.LEFT, padx=30, pady=30)

ventana.mainloop()