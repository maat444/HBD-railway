import tkinter as tk
import time
from datetime import datetime

def calcular_edad():
    try:
        fecha_nacimiento_str = entry_fecha.get()
        hora_nacimiento_str = entry_hora.get()

        # Intenta convertir la fecha y hora de nacimiento a objetos datetime
        fecha_nacimiento = datetime.strptime(fecha_nacimiento_str, "%Y-%m-%d")
        hora_nacimiento = datetime.strptime(hora_nacimiento_str, "%H:%M:%S")
        fecha_hora_nacimiento = datetime.combine(fecha_nacimiento, hora_nacimiento.time())

        ahora = datetime.now()
        diferencia = ahora - fecha_hora_nacimiento

        # Calcula los componentes de la edad
        anios = diferencia.days // 365
        meses = (diferencia.days % 365) // 30  # Aproximado
        dias = (diferencia.days % 365) % 30
        horas, segundos = divmod(diferencia.seconds, 3600)
        minutos, segundos = divmod(segundos, 60)

        etiqueta_edad.config(text=f"Edad: {anios} años, {meses} meses, {dias} días, {horas} horas, {minutos} minutos, {segundos} segundos", font=("Sylfaen", 14), bg="navy", fg="#FFD700")
        etiqueta_error.config(text="", font=("Sylfaen", 172), bg="navy", fg="#FFD700") #Limpiar mensaje de error
    except ValueError:
        etiqueta_error.config(text="Formato de fecha/hora incorrecto (AAAA-MM-DD HH:MM:SS)", font=("Sylfaen", 14), bg="navy", fg="#FFD700")

def actualizar_reloj():
    calcular_edad()
    ventana.after(1000, actualizar_reloj)

ventana = tk.Tk()
ventana.title("Edad personal")
ventana.config(bg="#696969")

#Entradas de fecha y hora
frame_entradas = tk.Frame(ventana) #Creamos un frame para organizar las entradas de fecha y hora
frame_entradas.pack(pady=10)

label_fecha = tk.Label(frame_entradas, text="Fecha de Nacimiento (AAAA-MM-DD):", font=("Sylfaen", 14), bg="navy", fg="#FFD700")
label_fecha.grid(row=0, column=0)
entry_fecha = tk.Entry(frame_entradas)
entry_fecha.grid(row=0, column=1)
entry_fecha.insert(0, "1985-08-25") #Valor por defecto

label_hora = tk.Label(frame_entradas, text="Hora de Nacimiento (HH:MM:SS):", font=("Sylfaen", 14), bg="navy", fg="#FFD700")
label_hora.grid(row=1, column=0)
entry_hora = tk.Entry(frame_entradas)
entry_hora.grid(row=1, column=1)
entry_hora.insert(0, "18:00:00") #Valor por defecto

etiqueta_edad = tk.Label(ventana, font=("Helvetica", 16), bg="#696969")
etiqueta_edad.pack(pady=10)

etiqueta_error = tk.Label(ventana, fg="red") #Etiqueta para mostrar errores
etiqueta_error.pack()

actualizar_reloj()

ventana.mainloop()