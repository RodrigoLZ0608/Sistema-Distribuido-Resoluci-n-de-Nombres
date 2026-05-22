import tkinter as tk
from tkinter import filedialog, simpledialog, messagebox, Listbox, Scrollbar
import base64
import requests
import os

SERVER_URL = "http://161.132.37.85:4567"
cache_archivos = []

def listar_archivos():
    global cache_archivos
    if cache_archivos:
        lista.delete(0, tk.END)
        for a in cache_archivos:
            lista.insert(tk.END, a)
        return

    try:
        r = requests.get(f"{SERVER_URL}/files")
        archivos = r.text.strip().split("\n")
        cache_archivos = archivos
        lista.delete(0, tk.END)
        for a in archivos:
            if a.strip():
                lista.insert(tk.END, a)
    except:
        messagebox.showerror("Error", "No se pudo conectar con el servidor.")

def recargar_lista():
    global cache_archivos
    cache_archivos = []
    listar_archivos()

def descargar_archivo():
    seleccion = lista.curselection()
    if not seleccion:
        messagebox.showinfo("Info", "Selecciona un archivo para descargar.")
        return

    nombre = lista.get(seleccion[0])

    url = f"{SERVER_URL}/download/{nombre}"
    ruta_destino = filedialog.asksaveasfilename(initialfile=nombre)
    if not ruta_destino:
        return

    try:
        r = requests.get(url)
        if r.status_code == 200:
            with open(ruta_destino, 'wb') as f:
                f.write(r.content)
            messagebox.showinfo("Descarga exitosa", f"Archivo guardado en:\n{ruta_destino}")
        else:
            messagebox.showerror("Error", f"No se pudo descargar: {r.status_code}")
    except Exception as e:
        messagebox.showerror("Error", str(e))

def subir_archivo():
    ruta = filedialog.askopenfilename()
    if not ruta:
        return

    try:
        with open(ruta, 'rb') as f:
            contenido = base64.b64encode(f.read()).decode('utf-8')

        filename = os.path.basename(ruta)
        existentes = lista.get(0, tk.END)
        if filename in existentes:
            opcion = messagebox.askyesno(
                "Archivo existente",
                f"El archivo '{filename}' ya existe.\n¿Deseas sobrescribirlo?\n\nSí = Sobrescribir\nNo = Renombrar"
            )
            modo = "overwrite" if opcion else "rename"
        else:
            modo = "rename"

        data = {
            "filename": filename,
            "content": contenido,
            "modo": modo
        }

        r = requests.post(f"{SERVER_URL}/upload_json", json=data)
        messagebox.showinfo("Respuesta", r.text)
        recargar_lista()

    except Exception as e:
        messagebox.showerror("Error", str(e))

def eliminar_archivo():
    seleccion = lista.curselection()
    if not seleccion:
        messagebox.showinfo("Info", "Selecciona un archivo para eliminar.")
        return

    nombre = lista.get(seleccion[0])
    confirmar = messagebox.askyesno("Confirmar", f"¿Eliminar '{nombre}' del servidor?")
    if confirmar:
        try:
            r = requests.delete(f"{SERVER_URL}/delete/{nombre}")
            if r.status_code == 200:
                messagebox.showinfo("Éxito", r.text)
                recargar_lista()
            else:
                messagebox.showerror("Error", r.text)
        except Exception as e:
            messagebox.showerror("Error", str(e))

# Ventana principal
ventana = tk.Tk()
ventana.title("Gestor de Archivos")
ventana.geometry("490x420")
ventana.resizable(False, False)

frame_botones = tk.Frame(ventana)
frame_botones.pack(pady=10)

btn_subir = tk.Button(frame_botones, text="Subir archivo", width=13, command=subir_archivo)
btn_subir.pack(side=tk.LEFT, padx=5)

btn_eliminar = tk.Button(frame_botones, text="Eliminar archivo", width=13, command=eliminar_archivo)
btn_eliminar.pack(side=tk.LEFT, padx=5)

btn_descargar = tk.Button(frame_botones, text="Descargar", width=13, command=descargar_archivo)
btn_descargar.pack(side=tk.LEFT, padx=5)

btn_actualizar = tk.Button(frame_botones, text="Actualizar", width=13, command=recargar_lista)
btn_actualizar.pack(side=tk.LEFT, padx=5)


frame_lista = tk.Frame(ventana)
frame_lista.pack(padx=20, fill=tk.BOTH, expand=True)

scroll = Scrollbar(frame_lista)
scroll.pack(side=tk.RIGHT, fill=tk.Y)

lista = Listbox(frame_lista, yscrollcommand=scroll.set, height=15, font=("Consolas", 10))
lista.pack(fill=tk.BOTH, expand=True)
scroll.config(command=lista.yview)

listar_archivos()
ventana.mainloop()
