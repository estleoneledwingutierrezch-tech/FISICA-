import tkinter as tk
from tkinter import messagebox
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# ==========================================
# CONFIGURACIÓN DE LA LÓGICA FÍSICA
# ==========================================
GRAVEDAD = 9.81  # m/s^2

def calcular_fisica(altura_inicial):
    """
    Calcula el tiempo total y la velocidad final usando las ecuaciones:
    t = sqrt(2h / g)
    v = g * t
    """
    tiempo_total = np.sqrt((2 * altura_inicial) / GRAVEDAD)
    velocidad_final = GRAVEDAD * tiempo_total
    return tiempo_total, velocidad_final

# ==========================================
# INTERFAZ GRÁFICA Y ANIMACIÓN
# ==========================================
class SimuladorCaidaLibre:
    def __init__(self, root):
        self.root = root
        self.root.title("Simulador de Caída Libre")
        self.root.geometry("900x600")
        self.root.configure(bg="white")

        # Variables de control
        self.ani = None
        self.altura_inicial = 10.0  # Valor por defecto en metros

        # --- PANEL DE CONTROLES (Izquierda) ---
        self.frame_controles = tk.Frame(root, bg="white", padx=20, pady=20)
        self.frame_controles.pack(side=tk.LEFT, fill=tk.Y)

        tk.Label(self.frame_controles, text="SIMULADOR DE CAÍDA LIBRE", font=("Arial", 14, "bold"), bg="white", fg="black").pack(pady=10)
        
        # Entrada de altura
        tk.Label(self.frame_controles, text="Altura Inicial (metros):", font=("Arial", 11), bg="white", fg="black").pack(pady=5)
        self.entry_altura = tk.Entry(self.frame_controles, font=("Arial", 11), width=10, bd=2, relief="groove")
        self.entry_altura.insert(0, "50")  # Valor inicial sugerido
        self.entry_altura.pack(pady=5)

        # Botón de simular
        self.btn_simular = tk.Button(self.frame_controles, text="Iniciar Simulación", font=("Arial", 11, "bold"), 
                                     bg="black", fg="white", activebackground="#333333", activeforeground="white",
                                     command=self.iniciar_simulacion)
        self.btn_simular.pack(pady=20, fill=tk.X)

        # Panel de Resultados
        tk.Label(self.frame_controles, text="RESULTADOS:", font=("Arial", 12, "bold"), bg="white", fg="black").pack(pady=10)
        
        self.lbl_tiempo = tk.Label(self.frame_controles, text="Tiempo de caída: -- s", font=("Arial", 11), bg="white", fg="black", anchor="w")
        self.lbl_tiempo.pack(pady=5, fill=tk.X)
        
        self.lbl_velocidad = tk.Label(self.frame_controles, text="Velocidad final: -- m/s", font=("Arial", 11), bg="white", fg="black", anchor="w")
        self.lbl_velocidad.pack(pady=5, fill=tk.X)

        # --- ÁREA GRÁFICA (Derecha) ---
        self.fig, self.ax = plt.subplots(figsize=(5, 6), facecolor='white')
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.root)
        self.canvas.get_tk_widget().pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        self.configurar_grafico(50)

    def configurar_grafico(self, altura):
        """Limpia y prepara el eje visual con fondo blanco y líneas negras."""
        self.ax.clear()
        self.ax.set_facecolor('white')
        self.ax.set_xlim(-1, 1)
        self.ax.set_ylim(-5, altura + 5)
        
        # Dibujar el suelo (línea negra)
        self.ax.axhline(0, color='black', linewidth=2)
        
        # Ocultar los ejes innecesarios para una estética limpia
        self.ax.spines['top'].set_visible(False)
        self.ax.spines['right'].set_visible(False)
        self.ax.spines['left'].set_color('black')
        self.ax.spines['bottom'].set_color('black')
        self.ax.get_xaxis().set_visible(False)  # Solo importa el eje Y de altura
        self.ax.set_ylabel("Altura (metros)", fontsize=11, color='black')
        
        # Objeto (Esfera negra en la posición inicial)
        self.proyectil, = self.ax.plot([], [], 'ko', markersize=15) # 'ko' significa Black (k) y Círculo (o)
        self.canvas.draw()

    def iniciar_simulacion(self):
        """Valida los datos, calcula las variables físicas e inicia la animación."""
        try:
            self.altura_inicial = float(self.entry_altura.get())
            if self.altura_inicial <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error de entrada", "Por favor, introduce una altura válida mayor que 0.")
            return

        # Detener animación previa si existe
        if self.ani and self.ani.event_source:
            self.ani.event_source.stop()

        # Cálculos Cinemáticos
        t_total, v_final = calcular_fisica(self.altura_inicial)
        
        # Actualizar textos de resultados en la interfaz
        self.lbl_tiempo.config(text=f"Tiempo de caída: {t_total:.2f} s")
        self.lbl_velocidad.config(text=f"Velocidad final: {v_final:.2f} m/s")

        # Preparar la animación
        self.configurar_grafico(self.altura_inicial)
        
        fps = 60
        num_frames = int(t_total * fps)
        if num_frames < 10: num_frames = 10 # Evitar errores con alturas muy pequeñas
        
        # Tiempos de la animación (desde 0 hasta t_total)
        self.tiempos_sim = np.linspace(0, t_total, num_frames)

        # Ejecutar animación animando los frames
        self.ani = FuncAnimation(
            self.fig, 
            self.actualizar_animacion, 
            frames=self.tiempos_sim, 
            blit=True, 
            interval=1000/fps, 
            repeat=False
        )
        self.canvas.draw()

    def actualizar_animacion(self, t):
        """Calcula la posición de la esfera en el instante 't' de la animación."""
        # y = h0 - 0.5 * g * t^2
        y_actual = self.altura_inicial - 0.5 * GRAVEDAD * (t ** 2)
        
        # Asegurar que no traspase el suelo de forma visual
        if y_actual < 0:
            y_actual = 0
            
        self.proyectil.set_data([0], [y_actual])
        return self.proyectil,

# ==========================================
# INICIO DE LA APLICACIÓN
# ==========================================
if __name__ == "__main__":
    root = tk.Tk()
    app = SimuladorCaidaLibre(root)
    root.mainloop()
    