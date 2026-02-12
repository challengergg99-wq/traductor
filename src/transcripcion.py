import tkinter as tk
from tkinter import messagebox
from tkinterdnd2 import DND_FILES, TkinterDnD
import threading
import os
import subprocess # Para abrir la carpeta en Windows
from main import procesar_audio_completo

class TraductorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("AI Translator JP-ES (Gemini Flash)")
        self.root.geometry("500x450")
        self.root.configure(bg="#1e1e1e")

        # Título
        tk.Label(root, text="Traductor Japonés IA", fg="#00ffcc", bg="#1e1e1e", 
                 font=("Segoe UI", 18, "bold")).pack(pady=20)

        # Zona de Arrastre
        self.drop_area = tk.Label(root, text="\n\n📥\nArrastra el audio aquí\n(MP3, WAV, M4A)", 
                                  bg="#2d2d2d", fg="#ffffff", relief="groove", bd=2, width=40, height=10)
        self.drop_area.pack(pady=10, padx=20)

        self.drop_area.drop_target_register(DND_FILES)
        self.drop_area.dnd_bind('<<Drop>>', self.procesar_evento)

        # Estado dinámico
        self.status = tk.StringVar(value="Esperando archivo...")
        self.status_label = tk.Label(root, textvariable=self.status, bg="#1e1e1e", fg="#aaaaaa")
        self.status_label.pack(pady=20)

    def procesar_evento(self, event):
        ruta = event.data.strip('{}')
        if ruta.lower().endswith(('.mp3', '.wav', '.m4a')):
            self.drop_area.configure(bg="#1a3a3a") # Cambio de color visual
            threading.Thread(target=self.hilo_traduccion, args=(ruta,), daemon=True).start()
        else:
            messagebox.showwarning("Formato no válido", "Por favor usa MP3, WAV o M4A.")

    def abrir_carpeta(self, ruta_archivo):
        # Abre el explorador de archivos y selecciona el archivo
        path = os.path.dirname(ruta_archivo)
        os.startfile(path)

    def hilo_traduccion(self, ruta):
        self.status.set("⏳ Transcribiendo y traduciendo...")
        try:
            # Uso de Gemini 3 Flash para procesamiento rápido
            jp, es = procesar_audio_completo(ruta)
            
            nombre_out = f"{os.path.splitext(ruta)[0]}_TRADUCIDO.txt"
            with open(nombre_out, "w", encoding="utf-8") as f:
                f.write(f"ORIGINAL:\n{jp}\n\nTRADUCCIÓN:\n{es}")
            
            self.status.set("✅ ¡Proceso completado!")
            self.drop_area.configure(bg="#2d2d2d")
            
            # Preguntar al usuario si desea abrir la ubicación
            if messagebox.askyesno("Éxito", "Traducción terminada.\n¿Deseas abrir la carpeta con el resultado?"):
                self.abrir_carpeta(nombre_out)
                
        except Exception as e:
            self.status.set("❌ Error en el proceso")
            self.drop_area.configure(bg="#3d1a1a")
            messagebox.showerror("Error", f"Detalle: {str(e)}")

if __name__ == "__main__":
    root = TkinterDnD.Tk()
    app = TraductorApp(root)
    root.mainloop()