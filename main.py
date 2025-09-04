import tkinter as tk
from tkinter import messagebox, simpledialog, filedialog
import csv
from backend_kml import generar_kml_backend  # Importa la función backend corregida

class KMLApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Generador de KML")
        self.puntos = []

        # Lista de puntos
        self.lista_label = tk.Label(root, text="Puntos ingresados (Lat, Lon):")
        self.lista_label.pack()
        self.lista_text = tk.Text(root, width=40, height=10, state='disabled')
        self.lista_text.pack()

        # Botones
        self.agregar_btn = tk.Button(root, text="Agregar punto manualmente", command=self.agregar_punto)
        self.agregar_btn.pack(pady=5)

        self.cargar_btn = tk.Button(root, text="Cargar puntos desde CSV", command=self.cargar_csv)
        self.cargar_btn.pack(pady=5)

        self.generar_btn = tk.Button(root, text="Generar KML", command=self.generar_kml)
        self.generar_btn.pack(pady=5)

    def agregar_punto(self):
        try:
            entrada = simpledialog.askstring(
                "Agregar punto",
                "Ingrese latitud y longitud separados por coma (ej: -32.2626, -65.03109):",
                parent=self.root
            )
            if entrada is None:
                return

            # Separar por coma y eliminar espacios en blanco
            partes = [p.strip() for p in entrada.split(",")]

            # Validar que haya exactamente 2 valores
            if len(partes) != 2:
                messagebox.showerror("Error", "Debe ingresar exactamente dos valores separados por una sola coma.")
                return

            # Convertir a float
            lat = float(partes[0])
            lon = float(partes[1])
            self.puntos.append((lat, lon))
            self.actualizar_lista()

        except ValueError:
            messagebox.showerror("Error", "Latitud y longitud deben ser números decimales.")

    def cargar_csv(self):
        ruta = filedialog.askopenfilename(
            title="Seleccionar archivo CSV",
            filetypes=[("CSV files", "*.csv")]
        )
        if not ruta:
            return
        try:
            with open(ruta, newline='', encoding='utf-8') as csvfile:
                reader = csv.reader(csvfile)
                for row in reader:
                    if len(row) != 2:
                        continue  # Ignorar filas mal formadas
                    lat_str, lon_str = row
                    lat = float(lat_str.strip())
                    lon = float(lon_str.strip())
                    self.puntos.append((lat, lon))
            self.actualizar_lista()
            messagebox.showinfo("Éxito", f"{len(self.puntos)} puntos cargados desde CSV.")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron cargar los puntos desde CSV:\n{e}")

    def actualizar_lista(self):
        self.lista_text.config(state='normal')
        self.lista_text.delete(1.0, tk.END)
        for i, (lat, lon) in enumerate(self.puntos, start=1):
            self.lista_text.insert(tk.END, f"{i}: ({lat}, {lon})\n")
        self.lista_text.config(state='disabled')

    def generar_kml(self):
        if len(self.puntos) < 3:
            messagebox.showwarning("Advertencia", "Se necesitan al menos 3 puntos para generar un polígono.")
            return
        try:
            archivo, area = generar_kml_backend(self.puntos)
            messagebox.showinfo("Éxito", f"KML generado: {archivo}\nÁrea aproximada: {area:.2f} m²")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo generar el KML: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = KMLApp(root)
    root.mainloop()
