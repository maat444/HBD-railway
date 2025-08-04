import tkinter as tk
import random
import math

class HeartExplosion:
    def __init__(self, root):
        self.root = root
        self.root.title("Corazón Explosivo")
        self.root.geometry("800x600")
        self.root.configure(bg='MediumPurple4')
        
        self.canvas = tk.Canvas(root, bg='DodgerBlue4', highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # Dibujar corazón inicial
        self.draw_heart(400, 300, 50)
        
        # Botón para detonar
        self.btn = tk.Button(root, text="¡Dame amor!", command=self.explode, 
                           font=("Impact", 16), bg='red', fg='white')
        self.btn.pack(pady=20)
        
        self.particles = []
        self.exploding = False
        
    def draw_heart(self, x, y, size):
        """Dibuja un corazón en la posición dada"""
        self.canvas.delete("heart")
        angle = 0
        points = []
        
        # Generar puntos para la forma del corazón
        while angle <= 2 * math.pi:
            px = x + 16 * math.sin(angle)**3 * size/50
            py = y - (13 * math.cos(angle) - 5 * math.cos(2*angle) - 
                  2 * math.cos(3*angle) - math.cos(4*angle)) * size/50
            points.append(px)
            points.append(py)
            angle += 0.02
        
        self.canvas.create_polygon(points, fill='red', outline='pink', 
                                 width=2, tags="heart")
    
    def explode(self):
        """Inicia la explosión del corazón"""
        self.btn.pack_forget()
        self.exploding = True
        self.canvas.delete("heart")
        
        # Crear partículas de explosión
        for _ in range(200):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(2, 10)
            size = random.randint(2, 6)
            color = random.choice(['#ff0000', '#ff1493', '#ff69b4', '#ffb6c1', '#00BFFF', '#00FF00', '#00FFFF', '#F0F8FF', '#FFD700'])
            
            self.particles.append({
                'x': 400,
                'y': 300,
                'vx': math.cos(angle) * speed,
                'vy': math.sin(angle) * speed,
                'size': size,
                'color': color,
                'life': random.randint(40, 100)
            })
        
        self.animate()
    
    def animate(self):
        """Anima las partículas de la explosión"""
        self.canvas.delete("particle")
        
        for p in self.particles[:]:
            # Actualizar posición
            p['x'] += p['vx']
            p['y'] += p['vy']
            p['vy'] += 0.1  # Gravedad
            p['life'] -= 1
            
            # Dibujar partícula
            self.canvas.create_oval(
                p['x'] - p['size'], 
                p['y'] - p['size'],
                p['x'] + p['size'], 
                p['y'] + p['size'],
                fill=p['color'], outline="", tags="particle"
            )
            
            # Eliminar partículas muertas
            if p['life'] <= 0:
                self.particles.remove(p)
        
        # Continuar animación si quedan partículas
        if self.particles:
            self.root.after(30, self.animate)
        else:
            # Mostrar mensaje final
            self.canvas.create_text(400, 300, text="¡TE AMO!",
                                   font=("Impact", 128, "bold"), 
                                   fill="magenta2", tags="text")
            self.root.after(3000, self.root.destroy)

if __name__ == "__main__":
    root = tk.Tk()
    app = HeartExplosion(root)
    root.mainloop()