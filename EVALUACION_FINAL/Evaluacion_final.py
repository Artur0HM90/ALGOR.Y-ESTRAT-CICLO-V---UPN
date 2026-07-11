import tkinter as tk
from tkinter import ttk, messagebox

class LoteTecnologico:
    def __init__(self, nombre, cantidad, valor_unitario):
        self.nombre = nombre
        self.cantidad = cantidad
        self.valor_unitario = valor_unitario
        # El valor total del lote se calcula: unitario x cantidad
        self.valor_total = valor_unitario * cantidad

class AppInventarioTech:
    def __init__(self, root):
        self.root = root
        self.root.title("TechStock Optimizer - Gestión de Almacén (Soles)")
        self.root.geometry("820x660")
        self.articulos = []
        
        # --- 1. INTERFAZ: REGISTRO DE PRODUCTOS ---
        f_reg = ttk.LabelFrame(root, text=" Registro de Lotes Entrantes ", padding=8)
        f_reg.pack(fill="x", padx=15, pady=8)
        
        ttk.Label(f_reg, text="Producto Tech:").grid(row=0, column=0, padx=4)
        self.txt_nom = ttk.Entry(f_reg, width=15)
        self.txt_nom.grid(row=0, column=1, padx=4)
        
        ttk.Label(f_reg, text="Cantidad (Uds):").grid(row=0, column=2, padx=4)
        self.txt_cant = ttk.Entry(f_reg, width=8)
        self.txt_cant.grid(row=0, column=3, padx=4)
        
        ttk.Label(f_reg, text="Valor Unitario (S/.):").grid(row=0, column=4, padx=4)
        self.txt_val = ttk.Entry(f_reg, width=8)
        self.txt_val.grid(row=0, column=5, padx=4)
        
        ttk.Button(f_reg, text="Registrar", command=self.agregar_lote).grid(row=0, column=6, padx=10)

        # --- 2. INTERFAZ: TABLA DE DATOS DISPONIBLES ---
        f_tab = ttk.LabelFrame(root, text=" Lotes en Espera de Almacenamiento ", padding=8)
        f_tab.pack(fill="both", expand=True, padx=15, pady=4)
        
        self.tabla = ttk.Treeview(f_tab, columns=("n","c","u","v"), show="headings", height=5)
        headings = [("n","Producto"), ("c","Cantidad (Uds)"), ("u","Valor Unitario (S/. / Ud)"), ("v","Valor Total (S/.)")]
        for col, text in headings:
            self.tabla.heading(col, text=text)
            self.tabla.column(col, width=150, anchor="center")
        self.tabla.pack(fill="both", expand=True)

        # Botones para gestionar la fila seleccionada
        f_acc = ttk.Frame(f_tab)
        f_acc.pack(fill="x", pady=(6, 0))
        ttk.Button(f_acc, text="✏️ Editar Seleccionado", command=self.editar_lote).pack(side="left", padx=4)
        ttk.Button(f_acc, text="🗑️ Eliminar Seleccionado", command=self.eliminar_lote).pack(side="left", padx=4)

        # Menú contextual (clic derecho) sobre la tabla
        self.menu = tk.Menu(self.root, tearoff=0)
        self.menu.add_command(label="✏️ Editar", command=self.editar_lote)
        self.menu.add_command(label="🗑️ Eliminar", command=self.eliminar_lote)
        self.tabla.bind("<Button-3>", self._menu_contextual)       # clic derecho (Windows/Linux)
        self.tabla.bind("<Button-2>", self._menu_contextual)       # clic derecho (macOS)
        self.tabla.bind("<Double-1>", lambda e: self.editar_lote()) # doble clic = editar

        # --- 3. INTERFAZ: CONTROL DE CAPACIDAD ---
        f_ctrl = ttk.Frame(root, padding=8)
        f_ctrl.pack(fill="x", padx=15, pady=4)
        
        ttk.Label(f_ctrl, text="Capacidad Máxima del Almacén (Unidades):", font=("Arial", 9, "bold")).pack(side="left")
        self.txt_cap = ttk.Entry(f_ctrl, width=10, font=("Arial", 9, "bold"))
        self.txt_cap.pack(side="left", padx=5)
        self.txt_cap.insert(0, "50")
        
        ttk.Button(f_ctrl, text="⚡ OPTIMIZAR ALMACÉN", command=self.optimizar).pack(side="right", padx=5)
        ttk.Button(f_ctrl, text="Vaciar Lista", command=self.limpiar).pack(side="right", padx=5)

        # --- 4. INTERFAZ: PANELES DE RESULTADOS (2 TÉCNICAS) ---
        f_res = ttk.LabelFrame(root, text=" Reporte Técnico de Ubicación de Stock ", padding=8)
        f_res.pack(fill="both", expand=True, padx=15, pady=8)
        
        # Bloque Voraz
        f_v = ttk.LabelFrame(f_res, text=" 1. Método Voraz (Fraccional) ")
        f_v.pack(side="left", fill="both", expand=True, padx=4)
        self.lbl_v = ttk.Label(f_v, text="Total Optimizado: S/. 0.00", font=("Arial", 10, "bold"), foreground="green")
        self.lbl_v.pack(anchor="w", padx=5)
        self.txt_v = tk.Text(f_v, height=8, width=35, font=("Consolas", 9), state="disabled")
        self.txt_v.pack(fill="both", expand=True, padx=5, pady=4)

        # Bloque Programación Dinámica
        f_d = ttk.LabelFrame(f_res, text=" 2. Prog. Dinámica (0/1 Enteros) ")
        f_d.pack(side="right", fill="both", expand=True, padx=4)
        self.lbl_d = ttk.Label(f_d, text="Total Optimizado: S/. 0.00", font=("Arial", 10, "bold"), foreground="blue")
        self.lbl_d.pack(anchor="w", padx=5)
        self.txt_d = tk.Text(f_d, height=8, width=35, font=("Consolas", 9), state="disabled")
        self.txt_d.pack(fill="both", expand=True, padx=5, pady=4)

    def _menu_contextual(self, event):
        # Selecciona la fila bajo el cursor y muestra el menú
        fila = self.tabla.identify_row(event.y)
        if fila:
            self.tabla.selection_set(fila)
            self.menu.tk_popup(event.x_root, event.y_root)

    def _fila_seleccionada(self):
        # Devuelve (item_id, indice) de la fila seleccionada o (None, None)
        sel = self.tabla.selection()
        if not sel:
            messagebox.showwarning("Aviso", "Selecciona un lote de la tabla primero.")
            return None, None
        item = sel[0]
        return item, self.tabla.index(item)

    def agregar_lote(self):
        try:
            n, c, u = self.txt_nom.get().strip(), int(self.txt_cant.get()), float(self.txt_val.get())
            if not n or c <= 0 or u <= 0: raise ValueError
            
            lote = LoteTecnologico(n, c, u)
            self.articulos.append(lote)
            self.tabla.insert("", "end", values=(lote.nombre, lote.cantidad, f"S/. {lote.valor_unitario:.2f}", f"S/. {lote.valor_total:.2f}"))
            
            for txt in (self.txt_nom, self.txt_cant, self.txt_val): txt.delete(0, tk.END)
        except ValueError:
            messagebox.showerror("Error de Entrada", "Campos inválidos. Cantidad y Valor deben ser números positivos.")

    def eliminar_lote(self):
        item, idx = self._fila_seleccionada()
        if item is None: return
        lote = self.articulos[idx]
        if messagebox.askyesno("Confirmar", f"¿Eliminar el lote '{lote.nombre}'?"):
            del self.articulos[idx]
            self.tabla.delete(item)

    def editar_lote(self):
        item, idx = self._fila_seleccionada()
        if item is None: return
        lote = self.articulos[idx]

        # Ventana emergente de edición
        win = tk.Toplevel(self.root)
        win.title("Editar Lote")
        win.geometry("300x180")
        win.transient(self.root)
        win.grab_set()

        ttk.Label(win, text="Producto Tech:").grid(row=0, column=0, padx=8, pady=6, sticky="e")
        e_nom = ttk.Entry(win, width=18); e_nom.grid(row=0, column=1, padx=8, pady=6)
        e_nom.insert(0, lote.nombre)

        ttk.Label(win, text="Cantidad (Uds):").grid(row=1, column=0, padx=8, pady=6, sticky="e")
        e_cant = ttk.Entry(win, width=18); e_cant.grid(row=1, column=1, padx=8, pady=6)
        e_cant.insert(0, str(lote.cantidad))

        ttk.Label(win, text="Valor Unitario (S/.):").grid(row=2, column=0, padx=8, pady=6, sticky="e")
        e_val = ttk.Entry(win, width=18); e_val.grid(row=2, column=1, padx=8, pady=6)
        e_val.insert(0, str(lote.valor_unitario))

        def guardar():
            try:
                n, c, u = e_nom.get().strip(), int(e_cant.get()), float(e_val.get())
                if not n or c <= 0 or u <= 0: raise ValueError
                nuevo = LoteTecnologico(n, c, u)
                self.articulos[idx] = nuevo
                self.tabla.item(item, values=(nuevo.nombre, nuevo.cantidad, f"S/. {nuevo.valor_unitario:.2f}", f"S/. {nuevo.valor_total:.2f}"))
                win.destroy()
            except ValueError:
                messagebox.showerror("Error de Entrada", "Campos inválidos. Cantidad y Valor deben ser números positivos.", parent=win)

        ttk.Button(win, text="Guardar Cambios", command=guardar).grid(row=3, column=0, columnspan=2, pady=12)

    def limpiar(self):
        self.articulos.clear()
        for item in self.tabla.get_children(): self.tabla.delete(item)
        self.lbl_v.config(text="Total Optimizado: S/. 0.00")
        self.lbl_d.config(text="Total Optimizado: S/. 0.00")
        self.mostrar_texto(self.txt_v, ""); self.mostrar_texto(self.txt_d, "")

    def mostrar_texto(self, widget, tx):
        widget.config(state="normal"); widget.delete("1.0", tk.END); widget.insert("1.0", tx); widget.config(state="disabled")

    def optimizar(self):
        if not self.articulos: return messagebox.showwarning("Aviso", "No hay lotes registrados para optimizar.")
        try:
            cap = int(self.txt_cap.get())
            if cap <= 0: raise ValueError
        except ValueError: return messagebox.showerror("Error", "La capacidad debe ser un número entero positivo.")

        # --- TÉCNICA 1: ALGORITMO VORAZ (GREEDY) ---
        ordenados = sorted(self.articulos, key=lambda x: x.valor_unitario, reverse=True)
        val_v, esp_v, rep_v = 0.0, 0, "Distribución Voraz:\n" + "-"*35 + "\n"
        for art in ordenados:
            if esp_v + art.cantidad <= cap:
                esp_v += art.cantidad; val_v += art.valor_total
                rep_v += f"• {art.nombre}\n  Admitido: 100% | Cant: {art.cantidad} Uds\n  Retorno: S/. {art.valor_total:.2f}\n\n"
            else:
                sobra = cap - esp_v
                frac = sobra / art.cantidad
                val_fraccion = art.valor_total * frac
                val_v += val_fraccion
                rep_v += f"• {art.nombre}\n  Admitido: {frac*100:.1f}% | Cant: {sobra} Uds\n  Retorno: S/. {val_fraccion:.2f}\n\n"
                break
        self.lbl_v.config(text=f"Total Optimizado: S/. {val_v:.2f}"); self.mostrar_texto(self.txt_v, rep_v)

        # --- TÉCNICA 2: PROGRAMACIÓN DINÁMICA (0/1) ---
        # Se trabaja en CÉNTIMOS (valor * 100) para no perder los decimales de los soles.
        n = len(self.articulos)
        valores_cent = [int(round(art.valor_total * 100)) for art in self.articulos]
        dp = [[0 for _ in range(cap + 1)] for _ in range(n + 1)]
        for i in range(1, n + 1):
            art = self.articulos[i-1]
            for w in range(1, cap + 1):
                if art.cantidad <= w:
                    dp[i][w] = max(dp[i-1][w], valores_cent[i-1] + dp[i-1][w - art.cantidad])
                else:
                    dp[i][w] = dp[i-1][w]

        val_d_cent, w, rep_d = dp[n][cap], cap, "Distribución Dinámica (0/1):\n" + "-"*35 + "\n"
        for i in range(n, 0, -1):
            if dp[i][w] != dp[i-1][w]:
                art = self.articulos[i-1]
                rep_d += f"• {art.nombre}\n  Admitido: Lote Entero | Cant: {art.cantidad} Uds\n  Retorno: S/. {art.valor_total:.2f}\n\n"
                w -= art.cantidad
        val_d = val_d_cent / 100.0  # Se vuelve a Soles para mostrar
        self.lbl_d.config(text=f"Total Optimizado: S/. {val_d:.2f}"); self.mostrar_texto(self.txt_d, rep_d if val_d_cent > 0 else "Espacio insuficiente para lotes enteros.")

if __name__ == "__main__":
    root = tk.Tk()
    app = AppInventarioTech(root)
    root.mainloop()