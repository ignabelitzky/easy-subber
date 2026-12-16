"""EasySubber desktop interface."""

import os
import queue
import tempfile
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from conversion import extract_audio
from transcription import transcribe_audio


MODELS = ("tiny", "base", "small", "medium", "large")
LANGUAGES = ("English", "Spanish", "French", "German", "Italian")


class EasySubberApp:
    def __init__(self, root):
        self.root = root
        self.results = queue.Queue()
        self.video = tk.StringVar()
        self.destination = tk.StringVar()
        self.model = tk.StringVar(value="large")
        self.language = tk.StringVar(value="English")
        self.status = tk.StringVar(value="Elegí un video para comenzar")

        root.title("EasySubber")
        root.geometry("680x520")
        root.minsize(560, 460)
        root.configure(bg="#f4f7fb")
        self._configure_style()
        self._build()
        root.after(100, self._check_results)

    def _configure_style(self):
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure("App.TFrame", background="#f4f7fb")
        style.configure("Card.TFrame", background="#ffffff")
        style.configure("Title.TLabel", background="#f4f7fb", foreground="#17243a", font=("Sans", 22, "bold"))
        style.configure("Subtitle.TLabel", background="#f4f7fb", foreground="#63748b", font=("Sans", 10))
        style.configure("Field.TLabel", background="#ffffff", foreground="#27364b", font=("Sans", 10, "bold"))
        style.configure("Hint.TLabel", background="#ffffff", foreground="#63748b", font=("Sans", 9))
        style.configure("Status.TLabel", background="#f4f7fb", foreground="#63748b", font=("Sans", 10))
        style.configure("TEntry", padding=7)
        style.configure("TCombobox", padding=7)
        style.configure("Action.TButton", padding=(18, 12), background="#3563e9", foreground="white", font=("Sans", 10, "bold"), borderwidth=0)
        style.map("Action.TButton", background=[("active", "#254fc5"), ("disabled", "#aab8dc")])
        style.configure("Browse.TButton", padding=(12, 7))

    def _build(self):
        page = ttk.Frame(self.root, style="App.TFrame", padding=28)
        page.pack(fill="both", expand=True)
        ttk.Label(page, text="EasySubber", style="Title.TLabel").pack(anchor="w")
        ttk.Label(page, text="Generá subtítulos para tus videos con Whisper", style="Subtitle.TLabel").pack(anchor="w", pady=(3, 22))

        card = ttk.Frame(page, style="Card.TFrame", padding=22)
        card.pack(fill="both", expand=True)
        card.columnconfigure(0, weight=1)

        ttk.Label(card, text="Video de origen", style="Field.TLabel").grid(row=0, column=0, sticky="w")
        video_row = ttk.Frame(card, style="Card.TFrame")
        video_row.grid(row=1, column=0, sticky="ew", pady=(7, 20))
        video_row.columnconfigure(0, weight=1)
        ttk.Entry(video_row, textvariable=self.video).grid(row=0, column=0, sticky="ew", padx=(0, 10))
        ttk.Button(video_row, text="Examinar", style="Browse.TButton", command=self._browse_video).grid(row=0, column=1)

        choices = ttk.Frame(card, style="Card.TFrame")
        choices.grid(row=2, column=0, sticky="ew", pady=(0, 20))
        for column in (0, 1):
            choices.columnconfigure(column, weight=1, uniform="choice")
        ttk.Label(choices, text="Modelo", style="Field.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(choices, text="Idioma del audio", style="Field.TLabel").grid(row=0, column=1, sticky="w", padx=(14, 0))
        ttk.Combobox(choices, textvariable=self.model, values=MODELS, state="readonly").grid(row=1, column=0, sticky="ew", pady=(7, 0))
        ttk.Combobox(choices, textvariable=self.language, values=LANGUAGES, state="readonly").grid(row=1, column=1, sticky="ew", padx=(14, 0), pady=(7, 0))
        ttk.Label(choices, text="Large descarga ~3 GB la primera vez", style="Hint.TLabel").grid(row=2, column=0, sticky="w", pady=(5, 0))

        ttk.Label(card, text="Guardar subtítulos en", style="Field.TLabel").grid(row=3, column=0, sticky="w")
        output_row = ttk.Frame(card, style="Card.TFrame")
        output_row.grid(row=4, column=0, sticky="ew", pady=(7, 20))
        output_row.columnconfigure(0, weight=1)
        ttk.Entry(output_row, textvariable=self.destination).grid(row=0, column=0, sticky="ew", padx=(0, 10))
        ttk.Button(output_row, text="Examinar", style="Browse.TButton", command=self._browse_destination).grid(row=0, column=1)

        self.start_button = ttk.Button(card, text="Generar subtítulos", style="Action.TButton", command=self._start)
        self.start_button.grid(row=5, column=0, sticky="ew")
        self.progress = ttk.Progressbar(page, mode="indeterminate")
        self.progress.pack(fill="x", pady=(20, 8))
        ttk.Label(page, textvariable=self.status, style="Status.TLabel").pack(anchor="w")

    def _browse_video(self):
        path = filedialog.askopenfilename(
            parent=self.root,
            title="Elegir video",
            filetypes=[
                ("Videos compatibles", "*.mkv *.mp4 *.avi *.mov *.webm *.mpeg *.mpg *.ts *.m2ts *.flv *.wmv *.ogv *.3gp"),
                ("Todos los archivos", "*.*"),
            ],
        )
        if path:
            self.video.set(path)
            self.destination.set(str(Path(path).with_suffix(".srt")))

    def _browse_destination(self):
        path = filedialog.asksaveasfilename(parent=self.root, title="Guardar subtítulos", defaultextension=".srt", initialfile=Path(self.destination.get()).name or "subtitulos.srt", filetypes=[("Subtítulos SRT", "*.srt")])
        if path:
            self.destination.set(path)

    def _start(self):
        video = Path(self.video.get()).expanduser()
        destination = Path(self.destination.get()).expanduser()
        if not video.is_file():
            messagebox.showerror("Video inválido", "Elegí un archivo de video existente.", parent=self.root)
            return
        if not self.destination.get().strip():
            messagebox.showerror("Destino inválido", "Elegí dónde guardar los subtítulos.", parent=self.root)
            return
        self.start_button.state(["disabled"])
        self.progress.start(12)
        self.status.set("Procesando audio y generando subtítulos…")
        threading.Thread(target=self._process, args=(str(video), str(destination), self.model.get(), self.language.get()), daemon=True).start()

    def _process(self, video, destination, model, language):
        try:
            with tempfile.TemporaryDirectory(prefix="easy-subber-") as temp_dir:
                audio = os.path.join(temp_dir, "audio.wav")
                if not extract_audio(video, audio):
                    raise RuntimeError("No se pudo extraer el audio del video.")
                transcribe_audio(audio, destination, model, language)
            self.results.put((True, destination))
        except Exception as error:
            self.results.put((False, str(error)))

    def _check_results(self):
        try:
            success, detail = self.results.get_nowait()
        except queue.Empty:
            self.root.after(100, self._check_results)
            return
        self.progress.stop()
        self.start_button.state(["!disabled"])
        if success:
            self.status.set("Subtítulos guardados correctamente")
            messagebox.showinfo("Listo", f"Subtítulos guardados en:\n{detail}", parent=self.root)
        else:
            self.status.set("No se pudieron generar los subtítulos")
            messagebox.showerror("Error", f"No se pudieron generar los subtítulos:\n{detail}", parent=self.root)
        self.root.after(100, self._check_results)


def main():
    root = tk.Tk()
    EasySubberApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
