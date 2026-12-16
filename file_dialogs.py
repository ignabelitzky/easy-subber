import tkinter as tk
from tkinter import filedialog

def select_video_file():
    """Open a file dialog to select a video file."""
    video_file_dialog = filedialog.askopenfilename(
        title="Select a video file",
        initialdir="~/",
        filetypes=[("Video files", "*.mkv *.mp4 *.avi *.mov *.webm *.mpeg *.mpg *.ts *.m2ts *.flv *.wmv *.ogv *.3gp"), ("All files", "*.*")]
    )
    return video_file_dialog

def save_subtitle_file():
    """Open a file dialog to select the save location."""
    save_path = filedialog.asksaveasfilename(
        title="Save Subtitle As",
        initialdir="~/",
        defaultextension=".srt",
        filetypes=[("Subtitle files", "*.srt")]
    )
    return save_path
