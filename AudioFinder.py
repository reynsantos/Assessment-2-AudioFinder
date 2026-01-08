# audiofinder_spotify.py
"""
AudioFinder - Spotify-themed Tkinter GUI for TheAudioDB API
Features:
- Search artist by name
- Show artist details (image, genre, biography)
- List albums and tracks for selected album

Spotify-inspired theme:
- Dark background
- Green accents
- Modern font styling
"""

import io
import requests
from PIL import Image, ImageTk
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext

# -------------------------
# Configuration / Constants
# -------------------------
API_KEY = "2"  # TheAudioDB test key
API_BASE = f"https://www.theaudiodb.com/api/v1/json/{API_KEY}"

# Spotify colors
BG_COLOR = "#121212"       # Dark background
FG_COLOR = "#FFFFFF"       # White text
ACCENT_COLOR = "#1DB954"   # Spotify green
LIST_BG = "#1E1E1E"        # Darker list background

# ---------------
# Helper Classes
# ---------------
class AudioDBClient:
    def __init__(self, base_url: str):
        self.base = base_url.rstrip('/')

    def search_artist(self, name: str):
        url = f"{self.base}/search.php"
        params = {"s": name}
        r = requests.get(url, params=params, timeout=8)
        r.raise_for_status()
        return r.json()

    def get_albums_by_artist_id(self, artist_id: str):
        url = f"{self.base}/album.php"
        params = {"i": artist_id}
        r = requests.get(url, params=params, timeout=8)
        r.raise_for_status()
        return r.json()

    def get_tracks_by_album_id(self, album_id: str):
        url = f"{self.base}/track.php"
        params = {"m": album_id}
        r = requests.get(url, params=params, timeout=8)
        r.raise_for_status()
        return r.json()

# ------------------------
# GUI / Application class
# ------------------------
class AudioFinderApp(tk.Tk):
    def __init__(self, api_client: AudioDBClient):
        super().__init__()
        self.title("AudioFinder - Spotify Theme")
        self.geometry("1000x600")
        self.configure(bg=BG_COLOR)
        self.api = api_client

        # -------------------------
        # Fonts
        self.title_font = ("Helvetica", 14, "bold")
        self.normal_font = ("Helvetica", 11)

        # Main panes
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=2)
        self.rowconfigure(1, weight=1)

        # Top: search area
        self.search_var = tk.StringVar()
        top_frame = tk.Frame(self, bg=BG_COLOR)
        top_frame.grid(row=0, column=0, columnspan=2, sticky="ew", padx=8, pady=8)
        top_frame.columnconfigure(1, weight=1)

        tk.Label(top_frame, text="Artist:", bg=BG_COLOR, fg=FG_COLOR, font=self.normal_font).grid(row=0, column=0, sticky="w")
        self.entry = tk.Entry(top_frame, textvariable=self.search_var, bg="#1E1E1E", fg=FG_COLOR, insertbackground=FG_COLOR)
        self.entry.grid(row=0, column=1, sticky="ew", padx=6)
        self.entry.bind("<Return>", lambda e: self.search_artist())

        self.search_btn = tk.Button(top_frame, text="Search", bg=ACCENT_COLOR, fg=BG_COLOR, command=self.search_artist, relief="flat")
        self.search_btn.grid(row=0, column=2, padx=6)

        # Left: search results / artist list
        left_frame = tk.Frame(self, bg=BG_COLOR)
        left_frame.grid(row=1, column=0, sticky="nsew", padx=(8,4), pady=8)
        left_frame.rowconfigure(1, weight=1)
        left_frame.columnconfigure(0, weight=1)

        tk.Label(left_frame, text="Results", bg=BG_COLOR, fg=FG_COLOR, font=self.title_font).grid(row=0, column=0, sticky="nw")
        self.artist_list = tk.Listbox(left_frame, bg=LIST_BG, fg=FG_COLOR, selectbackground=ACCENT_COLOR, exportselection=False)
        self.artist_list.grid(row=1, column=0, sticky="nsew")
        self.artist_list.bind("<<ListboxSelect>>", self.on_artist_select)

        # Right: artist details + albums/tracks
        right_frame = tk.Frame(self, bg=BG_COLOR)
        right_frame.grid(row=1, column=1, sticky="nsew", padx=(4,8), pady=8)
        right_frame.columnconfigure(0, weight=1)
        right_frame.rowconfigure(2, weight=1)

        # Artist top info: image + basic metadata
        info_frame = tk.Frame(right_frame, bg=BG_COLOR)
        info_frame.grid(row=0, column=0, sticky="ew")
        info_frame.columnconfigure(1, weight=1)

        self.artist_image_label = tk.Label(info_frame, bg=BG_COLOR)
        self.artist_image_label.grid(row=0, column=0, rowspan=3, sticky="nw", padx=(0,8))

        self.artist_name_var = tk.StringVar(value="Name:")
        tk.Label(info_frame, textvariable=self.artist_name_var, bg=BG_COLOR, fg=FG_COLOR, font=self.title_font).grid(row=0, column=1, sticky="w")
        self.artist_genre_var = tk.StringVar(value="Genre:")
        tk.Label(info_frame, textvariable=self.artist_genre_var, bg=BG_COLOR, fg=FG_COLOR, font=self.normal_font).grid(row=1, column=1, sticky="w")

        # Biography (scrollable)
        tk.Label(right_frame, text="Biography", bg=BG_COLOR, fg=FG_COLOR, font=self.title_font).grid(row=1, column=0, sticky="nw")
        self.bio_text = scrolledtext.ScrolledText(right_frame, height=8, wrap="word", bg=LIST_BG, fg=FG_COLOR, insertbackground=FG_COLOR)
        self.bio_text.grid(row=2, column=0, sticky="nsew", pady=(4,8))

        # Bottom: Albums and Tracks side-by-side
        bottom_frame = tk.Frame(right_frame, bg=BG_COLOR)
        bottom_frame.grid(row=3, column=0, sticky="ew")
        bottom_frame.columnconfigure(0, weight=1)
        bottom_frame.columnconfigure(1, weight=1)

        # Albums list
        albums_frame = tk.Frame(bottom_frame, bg=BG_COLOR)
        albums_frame.grid(row=0, column=0, sticky="nsew", padx=(0,6))
        tk.Label(albums_frame, text="Albums", bg=BG_COLOR, fg=FG_COLOR, font=self.title_font).grid(row=0, column=0, sticky="w")
        self.album_list = tk.Listbox(albums_frame, bg=LIST_BG, fg=FG_COLOR, selectbackground=ACCENT_COLOR, exportselection=False)
        self.album_list.grid(row=1, column=0, sticky="nsew")
        self.album_list.bind("<<ListboxSelect>>", self.on_album_select)

        # Tracks list
        tracks_frame = tk.Frame(bottom_frame, bg=BG_COLOR)
        tracks_frame.grid(row=0, column=1, sticky="nsew", padx=(6,0))
        tk.Label(tracks_frame, text="Tracks", bg=BG_COLOR, fg=FG_COLOR, font=self.title_font).grid(row=0, column=0, sticky="w")
        self.track_list = tk.Listbox(tracks_frame, bg=LIST_BG, fg=FG_COLOR, selectbackground=ACCENT_COLOR)
        self.track_list.grid(row=1, column=0, sticky="nsew")

        # Internal storage
        self.current_artists = []
        self.current_albums = []
        self.current_image = None

    # -------------------------
    # Event handlers & helpers
    # -------------------------
    def search_artist(self):
        query = self.search_var.get().strip()
        if not query:
            messagebox.showinfo("Input required", "Please enter an artist name to search.")
            return
        try:
            data = self.api.search_artist(query)
        except Exception as e:
            messagebox.showerror("API error", f"Failed to search artist: {e}")
            return

        artists = data.get("artists")
        self.artist_list.delete(0, tk.END)
        self.current_artists = []

        if not artists:
            self.artist_list.insert(tk.END, f"No results for '{query}'")
            return

        for art in artists:
            display = f"{art.get('strArtist')} ({art.get('strCountry') or 'Unknown'})"
            self.artist_list.insert(tk.END, display)
            self.current_artists.append(art)

    def on_artist_select(self, event):
        sel = self.artist_list.curselection()
        if not sel:
            return
        idx = sel[0]
        artist = self.current_artists[idx]

        # Update info
        self.artist_name_var.set(artist.get("strArtist", "Unknown Artist"))
        genre = ", ".join(filter(None, [artist.get("strGenre"), artist.get("strStyle")])) or "Unknown"
        self.artist_genre_var.set(f"Genre: {genre}")
        bio = artist.get("strBiographyEN") or "No biography available."
        self.bio_text.delete("1.0", tk.END)
        self.bio_text.insert(tk.END, bio)

        # Load image
        image_url = artist.get("strArtistThumb") or artist.get("strArtistBanner") or artist.get("strArtistLogo")
        if image_url:
            self.load_image_from_url(image_url, maxsize=(200, 200))
        else:
            self.artist_image_label.config(image="")

        # Albums
        artist_id = artist.get("idArtist")
        if artist_id:
            try:
                alb_data = self.api.get_albums_by_artist_id(artist_id)
            except Exception as e:
                messagebox.showerror("API error", f"Failed to fetch albums: {e}")
                return
            albums = alb_data.get("album")
            self.album_list.delete(0, tk.END)
            self.track_list.delete(0, tk.END)
            self.current_albums = []
            if albums:
                for a in albums:
                    title = a.get("strAlbum") or "Unknown Album"
                    year = a.get("intYearReleased") or ""
                    display = f"{title} {f'({year})' if year else ''}"
                    self.album_list.insert(tk.END, display)
                    self.current_albums.append(a)
            else:
                self.album_list.insert(tk.END, "No albums found")

    def on_album_select(self, event):
        sel = self.album_list.curselection()
        if not sel:
            return
        idx = sel[0]
        if idx >= len(self.current_albums):
            return
        album = self.current_albums[idx]
        album_id = album.get("idAlbum")
        if not album_id:
            return
        try:
            tracks_data = self.api.get_tracks_by_album_id(album_id)
        except Exception as e:
            messagebox.showerror("API error", f"Failed to fetch tracks: {e}")
            return
        tracks = tracks_data.get("track")
        self.track_list.delete(0, tk.END)
        if tracks:
            for t in tracks:
                name = t.get("strTrack") or "Unknown track"
                dur = t.get("intDuration")
                duration_str = f" — {dur}ms" if dur else ""
                self.track_list.insert(tk.END, f"{name}{duration_str}")
        else:
            self.track_list.insert(tk.END, "No tracks found")

    def load_image_from_url(self, url: str, maxsize=(300,300)):
        try:
            r = requests.get(url, timeout=8)
            r.raise_for_status()
            image_data = r.content
            img = Image.open(io.BytesIO(image_data))
            img.thumbnail(maxsize, Image.Resampling.LANCZOS)
            tk_img = ImageTk.PhotoImage(img)
            self.current_image = tk_img
            self.artist_image_label.config(image=tk_img)
        except Exception as e:
            self.artist_image_label.config(image="")
            print("Failed to load image:", e)

# ------------------------
# Main launcher
# ------------------------
def main():
    api = AudioDBClient(API_BASE)
    app = AudioFinderApp(api)
    app.mainloop()

if __name__ == "__main__":
    main()
