import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import yt_dlp
import threading
import re
import os
from PIL import Image, ImageTk
import sys

FONTE = ("Segoe UI Variable", 10)
FONTE_BOTAO = ("Segoe UI Variable", 10, "bold")

def caminho_recurso(nome):
    try:
        base = sys._MEIPASS
    except:
        base = os.path.abspath(".")
    return os.path.join(base, nome)

def escolher_pasta():
    if pasta := filedialog.askdirectory():
        pasta_label.config(text=pasta)
        
def atualizar_progresso(percent, texto):
    def _update():
        progress_bar['value'] = percent
        status_label.config(text=texto)
    root.after(0, _update)

def progresso_hook(d):
    if d['status'] == 'downloading':
        percent = d.get('_percent_str', '0%').strip()
        percent = re.sub(r'[^\d\.]', '', percent)

        try:
            percent = float(percent)
            percent = min(percent, 100)
            atualizar_progresso(percent, f"Baixando... {percent:.0f}%")
        except:
            pass

    elif d['status'] == 'finished':
        atualizar_progresso(100, "Finalizando...")

def baixar_audio(url, pasta):
    ydl_opts = {'format': 'bestaudio[ext=m4a]/bestaudio', 'outtmpl': f'{pasta}/%(title)s.%(ext)s', 'progress_hooks': [progresso_hook], 'quiet': True}
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl: ydl.download([url])
        atualizar_status("Áudio pronto (.m4a)")
    except Exception as e: atualizar_status(f"Erro: {e}")

def baixar_video(url, qualidade, pasta):
    res = int(qualidade.split("p")[0])
    formato = f'bestvideo[height<={res}]' if res >= 1080 else f'best[ext=mp4][height<={res}]/best[ext=mp4]'
    atualizar_status("Alta qualidade..." if res >= 1080 else "Baixando com áudio")
    ydl_opts = {'format': formato, 'outtmpl': f'{pasta}/%(title)s.%(ext)s', 'progress_hooks': [progresso_hook], 'quiet': True}
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl: ydl.download([url])
        atualizar_status("Vídeo pronto")
    except Exception as e: atualizar_status(f"Erro: {e}")

def iniciar(tipo):
    url, pasta = entrada.get(), pasta_label.cget("text")
    if not url or url == "Cole o link aqui...": return messagebox.showwarning("Aviso", "Insira um link!")
    if pasta == "Nenhuma pasta": return messagebox.showwarning("Aviso", "Escolha uma pasta!")

    progress_bar['value'] = 0
    atualizar_status("Iniciando...")
    
    if tipo == "audio": threading.Thread(target=baixar_audio, args=(url, pasta)).start()
    else: threading.Thread(target=baixar_video, args=(url, qualidade.get(), pasta)).start()

def atualizar_status(txt):
    status_label.config(text=txt)

root = tk.Tk()
root.title("NYoutube")
root.geometry("560x400")
root.configure(bg="#121212")
root.resizable(False, False)

root.iconbitmap(caminho_recurso("NYoutube.ico"))

style = ttk.Style()
style.theme_use('default')

style.configure("TProgressbar", thickness=6)

style.configure(
    "Rounded.TButton",
    font=FONTE_BOTAO,
    padding=10,
    relief="flat",
    borderwidth=0
)

style.map(
    "Rounded.TButton",
    background=[("active", "#d94d3d"), ("!active", "#e85c4a")],
    foreground=[("!disabled", "white")]
)

img = Image.open(caminho_recurso("NYoutube.png"))
img = img.resize((64, 64))
logo = ImageTk.PhotoImage(img)

frame_top = tk.Frame(root, bg="#121212")
frame_top.pack(pady=10)

tk.Label(frame_top, image=logo, bg="#121212").pack()

tk.Label(
    frame_top,
    text="NYoutube",
    font=("Segoe UI Variable", 16, "bold"),
    fg="#eaeaea",
    bg="#121212"
).pack()

entrada = tk.Entry(
    root,
    width=55,
    font=FONTE,
    bg="#1a1a1a",
    fg="white",
    insertbackground="white",
    relief="flat"
)

def on_focus_in(event):
    if entrada.get() == "Cole o link aqui...":
        entrada.delete(0, tk.END)
        entrada.config(fg="white")

def on_focus_out(event):
    if entrada.get() == "":
        entrada.insert(0, "Cole o link aqui...")
        entrada.config(fg="gray")

entrada.pack(pady=10)
entrada.insert(0, "Cole o link aqui...")
entrada.config(fg="gray")

entrada.bind("<FocusIn>", on_focus_in)
entrada.bind("<FocusOut>", on_focus_out)

tk.Button(
    root,
    text="Selecionar pasta",
    command=escolher_pasta,
    bg="#2a2a2a",
    fg="white",
    relief="flat",
    width=18,
    font=FONTE
).pack()

pasta_label = tk.Label(
    root,
    text="Nenhuma pasta",
    fg="gray",
    bg="#121212",
    font=FONTE
)
pasta_label.pack(pady=5)

frame_q = tk.Frame(root, bg="#121212")
frame_q.pack(pady=5)

tk.Label(frame_q, text="Qualidade:", fg="#aaaaaa", bg="#121212", font=FONTE).pack(side="left")

qualidade = tk.StringVar(value="720p (com áudio)")

tk.OptionMenu(
    frame_q,
    qualidade,
    "144p (com áudio)",
    "360p (com áudio)",
    "720p (com áudio)",
    "1080p (sem áudio)",
    "1440p (sem áudio)",
    "2160p (sem áudio)"
).pack(side="left")

frame = tk.Frame(root, bg="#121212")
frame.pack(pady=10)

ttk.Button(
    frame,
    text="Baixar Vídeo",
    command=lambda: iniciar("video"),
    style="Rounded.TButton"
).grid(row=0, column=0, padx=10)

ttk.Button(
    frame,
    text="Baixar Áudio",
    command=lambda: iniciar("audio"),
    style="Rounded.TButton"
).grid(row=0, column=1, padx=10)

progress_bar = ttk.Progressbar(
    root,
    orient="horizontal",
    length=350,
    mode="determinate"
)
progress_bar.pack(pady=15)

status_label = tk.Label(
    root,
    text="Pronto",
    fg="#eaeaea",
    bg="#121212",
    font=FONTE,
    wraplength=400,
    justify="center"
)
status_label.pack()

root.mainloop()