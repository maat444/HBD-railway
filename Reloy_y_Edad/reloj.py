import tkinter as tk
import time

def actualizar_reloj():
    fecha_actual = time.strftime("%Y-%m-%d")
    hora_actual = time.strftime("%H:%M:%S")
    etiqueta_fecha.config(text=fecha_actual)
    etiqueta_hora.config(text=hora_actual)
    ventana.after(1000, actualizar_reloj)

ventana = tk.Tk()
ventana.title("Fecha y hora en Colombia")
ventana.config(bg="#FF0000")

# Etiquetas separadas para fecha y hora
etiqueta_fecha = tk.Label(ventana, font=("Sylfaen", 36), bg="navy", fg="#FFD700")
etiqueta_fecha.pack(padx=20, pady=20)  # Padding superior, sin padding inferior

etiqueta_hora = tk.Label(ventana, font=("Sylfaen", 172), bg="navy", fg="#FFD700")
etiqueta_hora.pack(padx=20, pady=20) #Reduje el padding para que quepa la fecha


actualizar_reloj()

ventana.mainloop()