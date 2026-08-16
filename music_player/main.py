import os
import time
import tkinter as tk
from tkinter import ttk

import pygame
from PIL import Image, ImageTk
from mutagen.mp3 import MP3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SONGS_DIR = os.path.join(BASE_DIR, "assets", "songs")
BACKGROUND_IMAGE = os.path.join(BASE_DIR, "assets", "background.png")
WINDOW_TITLE = "My Playlist Player"
WINDOW_SIZE = (1080, 720)

def load_playlist():
    if not os.path.isdir(SONGS_DIR):
        return []
    files = [f for f in os.listdir(SONGS_DIR) if f.lower().endswith(".mp3")]
    files.sort()
    return [os.path.join(SONGS_DIR, f) for f in files]


class MusicPlayer:
    def __init__(self, root):
        self.root = root
        self.root.title(WINDOW_TITLE)
        self.root.geometry(f"{WINDOW_SIZE[0]}x{WINDOW_SIZE[1]}")
        self.root.resizable(False, False)

        pygame.mixer.init()

        self.playlist = load_playlist()
        self.current_index = 0
        self.is_playing = False
        self.is_muted = False
        self.volume_before_mute = 0.99
        self.duration = 0.0          
        self.start_offset = 0.0  
        self.play_started_at = None
        self.user_is_dragging_slider = False

        pygame.mixer.music.set_volume(self.volume_before_mute)

        self._build_background()
        self._build_ui()

        if self.playlist:
            self._load_song(self.current_index, autoplay=False)
        else:
            self.song_label.config(
                text="No songs found. Add .mp3 files to assets/songs/"
            )

        self._tick()

    # __________________________________________________________________

    # UI SETUP
    # __________________________________________________________________
    def _build_background(self):
        canvas = tk.Canvas(self.root, width=WINDOW_SIZE[0], height=WINDOW_SIZE[1],
                            highlightthickness=0)
        canvas.pack(fill="both", expand=True)
        self.canvas = canvas

        if os.path.isfile(BACKGROUND_IMAGE):
            img = Image.open(BACKGROUND_IMAGE).resize(WINDOW_SIZE)
            self.bg_photo = ImageTk.PhotoImage(img)
            canvas.create_image(0, 0, image=self.bg_photo, anchor="nw")
        else:
            canvas.create_rectangle(0, 0, WINDOW_SIZE[0], WINDOW_SIZE[1],
                                     fill="#1e1e1e", outline="")
            canvas.create_text(
                WINDOW_SIZE[0] // 2, 30,
                text="(No background.jpg found in assets/ - using dark background)",
                fill="#888888", font=("Segoe UI", 9)
            )

    def _build_ui(self):
        panel = tk.Frame(self.root, bg="#E7D3A1")
        self.canvas.create_window(
            WINDOW_SIZE[0] // 2, WINDOW_SIZE[1] - 600,
            window=panel, width=WINDOW_SIZE[0] - 60, height=160
        )

        self.song_label = tk.Label(
            panel, text="", fg="black", bg="#E7D3A1",
            font=("Segoe UI", 24, "bold")
        )
        self.song_label.pack(pady=(10, 5))

        # Time labels + slider
        slider_frame = tk.Frame(panel, bg="#E7D3A1")
        slider_frame.pack(fill="x", padx=20)

        self.current_time_label = tk.Label(slider_frame, text="0:00", fg="black", bg="#E7D3A1")
        self.current_time_label.pack(side="left")

        self.duration_slider = ttk.Scale(
            slider_frame, from_=0, to=100, orient="horizontal",
            command=self._on_slider_drag
        )
        self.duration_slider.pack(side="left", fill="x", expand=True, padx=10)
        self.duration_slider.bind("<ButtonPress-1>", self._slider_press)
        self.duration_slider.bind("<ButtonRelease-1>", self._slider_release)

        self.total_time_label = tk.Label(slider_frame, text="0:00", fg="black", bg="#E7D3A1")
        self.total_time_label.pack(side="left")

        # Buttons row: Previous, Play/Pause, Next, Mute
        btn_frame = tk.Frame(panel, bg="#E7D3A1")
        btn_frame.pack(pady=15)

        btn_style = {"font": ("Segoe UI", 12), "width": 6, "bg": "#E7D3A1",
                     "fg": "black", "activebackground": "#E7D3A1", "bd": 0}

        self.prev_btn = tk.Button(btn_frame, text="⏮Prev", command=self.prev_song, **btn_style)
        self.prev_btn.grid(row=0, column=0, padx=8)

        self.play_pause_btn = tk.Button(btn_frame, text="▶Play", command=self.toggle_play, **btn_style)
        self.play_pause_btn.grid(row=0, column=1, padx=8)

        self.next_btn = tk.Button(btn_frame, text="⏭Next", command=self.next_song, **btn_style)
        self.next_btn.grid(row=0, column=2, padx=8)

        self.mute_btn = tk.Button(btn_frame, text="🔊Mute", command=self.toggle_mute, **btn_style)
        self.mute_btn.grid(row=0, column=3, padx=8)

    # __________________________________________________________________
    # PLAYLIST / PLAYBACK
    # __________________________________________________________________
    def _load_song(self, index, autoplay=True):
        path = self.playlist[index]
        try:
            self.duration = MP3(path).info.length
        except Exception:
            self.duration = 0.0

        pygame.mixer.music.load(path)
        self.start_offset = 0.0
        self.duration_slider.config(to=max(self.duration, 1))
        self.duration_slider.set(0)
        self.total_time_label.config(text=self._format_time(self.duration))
        self.current_time_label.config(text="0:00")
        self.song_label.config(text=os.path.splitext(os.path.basename(path))[0])

        if autoplay:
            pygame.mixer.music.play()
            self.play_started_at = time.time()
            self.is_playing = True
            self.play_pause_btn.config(text="⏸Pause")
        else:
            self.is_playing = False
            self.play_started_at = None
            self.play_pause_btn.config(text="▶Play")

    def toggle_play(self):
        if not self.playlist:
            return
        if self.is_playing:
            pygame.mixer.music.pause()
            self.start_offset = self._current_position()
            self.play_started_at = None
            self.is_playing = False
            self.play_pause_btn.config(text="▶Play")
        else:
            if pygame.mixer.music.get_busy() or self.start_offset > 0:
                pygame.mixer.music.unpause()
            else:
                pygame.mixer.music.play()
            self.play_started_at = time.time()
            self.is_playing = True
            self.play_pause_btn.config(text="⏸Pause")

    def next_song(self):
        if not self.playlist:
            return
        self.current_index = (self.current_index + 1) % len(self.playlist)
        self._load_song(self.current_index, autoplay=True)

    def prev_song(self):
        if not self.playlist:
            return
        self.current_index = (self.current_index - 1) % len(self.playlist)
        self._load_song(self.current_index, autoplay=True)

    def toggle_mute(self):
        if self.is_muted:
            pygame.mixer.music.set_volume(self.volume_before_mute)
            self.mute_btn.config(text="🔊Unmute")
            self.is_muted = False
        else:
            self.volume_before_mute = pygame.mixer.music.get_volume()
            pygame.mixer.music.set_volume(0.0)
            self.mute_btn.config(text="🔇Mute")
            self.is_muted = True

    # __________________________________________________________________
    # SLIDER / SEEK HANDLING
    # __________________________________________________________________
    def _slider_press(self, _event):
        self.user_is_dragging_slider = True

    def _slider_release(self, _event):
        seek_pos = self.duration_slider.get()
        pygame.mixer.music.play(start=seek_pos)
        self.start_offset = seek_pos
        self.play_started_at = time.time()
        self.is_playing = True
        self.play_pause_btn.config(text="⏸ Pause")
        self.user_is_dragging_slider = False

    def _on_slider_drag(self, value):
        if self.user_is_dragging_slider:
            self.current_time_label.config(text=self._format_time(float(value)))

    # _________________________________________________________________
    # HELPERS
    # _________________________________________________________________
    def _current_position(self):
        if self.is_playing and self.play_started_at is not None:
            return self.start_offset + (time.time() - self.play_started_at)
        return self.start_offset

    @staticmethod
    def _format_time(seconds):
        seconds = max(0, int(seconds))
        return f"{seconds // 60}:{seconds % 60:02d}"

    def _tick(self):
        if self.playlist and not self.user_is_dragging_slider:
            pos = self._current_position()

            if self.is_playing and self.duration and pos >= self.duration - 0.3:
                self.next_song()
            else:
                pos = min(pos, self.duration if self.duration else pos)
                self.duration_slider.set(pos)
                self.current_time_label.config(text=self._format_time(pos))

        self.root.after(300, self._tick)


def main():
    os.makedirs(SONGS_DIR, exist_ok=True)
    root = tk.Tk()
    MusicPlayer(root)
    root.mainloop()


if __name__ == "__main__":
    main()
