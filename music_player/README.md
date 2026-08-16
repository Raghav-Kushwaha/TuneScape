# My Playlist Player

A simple desktop music player with a static background, a predecided playlist,
and 5 controls: **Play/Pause, Previous, Next, Duration slider (seek), Mute**.

## Folder structure

```
music_player/
├── main.py
├── requirements.txt
└── assets/
    ├── background.jpg      <- put your background image here
    └── songs/               <- put your .mp3 files here (this becomes the playlist)
        ├── 01 - First Song.mp3
        ├── 02 - Second Song.mp3
        └── 03 - Third Song.mp3
```

## Setup

1. Install Python 3.9+ if you don't have it.
2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Add your files:
   - Put a background image at `assets/background.jpg` (any size, it gets scaled
     to fit the window , jpg or png both work, just keep the filename/extension
     matching what's in `main.py`, or edit `BACKGROUND_IMAGE` at the top of
     `main.py`).
   - Put your `.mp3` files inside `assets/songs/`. The playlist order is
     alphabetical, so prefix filenames with numbers (`01 - `, `02 - `, ...)
     if you want a specific play order.
4. Run it:
   ```
   python main.py
   ```

## Notes

- The player auto-advances to the next song when one finishes, and loops back
  to the first song after the last one.
- Only `.mp3` files are picked up currently. If you want `.wav`/`.ogg` support
  too, edit the `load_playlist()` function in `main.py` (change the
  `.endswith(".mp3")` check).
- If no `background.jpg` is found, it falls back to a plain dark background
  so the app still runs.
- Seeking (dragging the slider) works well for most standard mp3 files, but
  seek accuracy can vary slightly depending on how the mp3 was encoded — this
  is a known quirk of the underlying audio library, not a bug in your files.
