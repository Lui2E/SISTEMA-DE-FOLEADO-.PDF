import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import fitz  # PyMuPDF
from num2words import num2words

class FoleadorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Foleador Pro - Python & Tkinter")
        self.root.geometry("450x600")
        self.root.resizable(False, False)
        
        self.ruta_pdf = tk.StringVar()
        
        # --- INTERFAZ ---
        tk.Label(root, text="SISTEMA DE FOLEADO PDF", font=("Arial", 14, "bold"), fg="#2c3e50").pack(pady=15)
        
        frame_file = tk.LabelFrame(root, text=" 1. Seleccione el documento ", padx=10, pady=10)
        frame_file.pack(padx=20, fill="x")
        
        tk.Entry(frame_file, textvariable=self.ruta_pdf, width=30, state="readonly").pack(side="left", padx=5)
        tk.Button(frame_file, text="Buscar PDF", command=self.seleccionar_archivo, bg="#3498db", fg="white").pack(side="left")

        frame_opts = tk.LabelFrame(root, text=" 2. Configuración de foleado ", padx=10, pady=10)
        frame_opts.pack(padx=20, pady=15, fill="x")

        tk.Label(frame_opts, text="Dirección:").grid(row=0, column=0, sticky="w", pady=5)
        self.modo = ttk.Combobox(frame_opts, values=["Normal (1, 2, 3...)", "Invertido (...3, 2, 1)"], state="readonly")
        self.modo.current(0)
        self.modo.grid(row=0, column=1, pady=5, padx=5)

        tk.Label(frame_opts, text="Ubicación:").grid(row=1, column=0, sticky="w", pady=5)
        self.posicion = ttk.Combobox(frame_opts, values=["Superior Derecha", "Superior Izquierda", "Inferior Derecha", "Inferior Izquierda"], state="readonly")
        self.posicion.current(0)
        self.posicion.grid(row=1, column=1, pady=5, padx=5)

        tk.Label(frame_opts, text="Tamaño fuente:").grid(row=2, column=0, sticky="w", pady=5)
        self.size = tk.Spinbox(frame_opts, from_=8, to=50, width=18)
        self.size.delete(0, "end")
        self.size.insert(0, "12")
        self.size.grid(row=2, column=1, pady=5, padx=5)

        tk.Label(frame_opts, text="Color texto:").grid(row=3, column=0, sticky="w", pady=5)
        self.color = ttk.Combobox(frame_opts, values=["Negro", "Rojo", "Azul", "Verde"], state="readonly")
        self.color.current(0)
        self.color.grid(row=3, column=1, pady=5, padx=5)

        self.btn_generar = tk.Button(root, text="GENERAR PDF FOLEADO", 
                                     bg="#27ae60", fg="white", 
                                     font=("Arial", 11, "bold"), 
                                     height=2, command=self.procesar_pdf)
        self.btn_generar.pack(pady=20, padx=20, fill="x")

    def seleccionar_archivo(self):
        ruta = filedialog.askopenfilename(filetypes=[("Archivos PDF", "*.pdf")])
        if ruta:
            self.ruta_pdf.set(ruta)

    def obtener_punto(self, pagina, pos_nombre):
        rect = pagina.rect
        m = 35 
        # Aumentamos un poco el margen de retroceso (x) para que el texto no se corte
        if pos_nombre == "Superior Derecha":
            return fitz.Point(rect.width - 50, m)
        elif pos_nombre == "Superior Izquierda":
            return fitz.Point(m, m)
        elif pos_nombre == "Inferior Derecha":
            return fitz.Point(rect.width - 50, rect.height - m)
        else: # Inferior Izquierda
            return fitz.Point(m, rect.height - m)

    def procesar_pdf(self):
        if not self.ruta_pdf.get():
            messagebox.showwarning("Atención", "Por favor, cargue un archivo PDF primero.")
            return
        
        try:
            doc = fitz.open(self.ruta_pdf.get())
            total = len(doc)
            
            mapa_colores = {
                "Negro": (0, 0, 0), "Rojo": (1, 0, 0),
                "Azul": (0, 0, 1), "Verde": (0, 0.5, 0)
            }
            color_sel = mapa_colores.get(self.color.get(), (0,0,0))
            fuente_size = int(self.size.get())
            
            nombre_sugerido = self.ruta_pdf.get().replace(".pdf", "_FOLEADO.pdf")
            ruta_guardado = filedialog.asksaveasfilename(
                defaultextension=".pdf",
                filetypes=[("Archivos PDF", "*.pdf")],
                initialfile=nombre_sugerido,
                title="¿Dónde desea guardar el archivo foleado?"
            )
            
            if not ruta_guardado:
                return

            for i, pagina in enumerate(doc):
                num_folio = i + 1 if "Normal" in self.modo.get() else total - i
                
                # Convertir número a letras
                letras_folio = f"({num2words(num_folio, lang='es').upper()})"
                
                punto_numero = self.obtener_punto(pagina, self.posicion.get())
                
                # CORRECCIÓN DE FUENTE: Usamos "helv" que es la más compatible
                # Para negrita usamos "hebo" (Helvetica-Bold) o simplemente "helv"
                pagina.insert_text(punto_numero, str(num_folio), 
                                   fontsize=fuente_size, 
                                   color=color_sel,
                                   fontname="helv") 

                # Punto para las letras (un poco más abajo)
                punto_letras = fitz.Point(punto_numero.x, punto_numero.y + (fuente_size * 0.8))
                
                pagina.insert_text(punto_letras, letras_folio, 
                                   fontsize=max(6, fuente_size - 4),
                                   color=color_sel,
                                   fontname="helv")

            doc.save(ruta_guardado)
            doc.close()
            messagebox.showinfo("Proceso Terminado", "¡Éxito! PDF foleado correctamente.")
            
        except Exception as e:
            messagebox.showerror("Error", f"Ocurrió un problema: {str(e)}")

if __name__ == "__main__":
    root = tk.Tk()
    app = FoleadorApp(root)
    root.mainloop()