import ctypes
from ctypes import wintypes
import os
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk


SPI_SETDESKWALLPAPER = 20
SPIF_UPDATEINIFILE = 0x01
SPIF_SENDCHANGE = 0x02


WALLPAPER_STYLES = {
    "Center":  (0, 0),   
    "Tile":    (0, 1),
    "Stretch": (2, 0),
    "Fit":     (6, 0),
    "Fill":    (10, 0),
    "Span":    (22, 0),
}

def set_wallpaper_style(style_name):
    """Write the wallpaper style to the registry."""
    import winreg
    style, tile = WALLPAPER_STYLES[style_name]
    key = winreg.OpenKey(
        winreg.HKEY_CURRENT_USER,
        r"Control Panel\Desktop",
        0,
        winreg.KEY_SET_VALUE
    )
    winreg.SetValueEx(key, "WallpaperStyle", 0, winreg.REG_SZ, str(style))
    winreg.SetValueEx(key, "TileWallpaper", 0, winreg.REG_SZ, str(tile))
    winreg.CloseKey(key)

def set_wallpaper(image_path, style_name):
    """Set the desktop wallpaper and refresh it."""
    if not os.path.isfile(image_path):
        raise FileNotFoundError(image_path)


    image_path = os.path.abspath(image_path)

    set_wallpaper_style(style_name)


    result = ctypes.windll.user32.SystemParametersInfoW(
        SPI_SETDESKWALLPAPER,
        0,
        image_path,
        SPIF_UPDATEINIFILE | SPIF_SENDCHANGE
    )
    if not result:
        raise ctypes.WinError()


class WallpaperTool:
    def __init__(self, root):
        self.root = root
        self.root.title("Wallpaper Changer")
        self.root.geometry("420x220")
        self.root.resizable(False, False)

        self.image_path = tk.StringVar()

        # Path row
        tk.Label(root, text="Image:").grid(row=0, column=0, padx=10, pady=10, sticky="w")
        tk.Entry(root, textvariable=self.image_path, width=35).grid(row=0, column=1, padx=5, pady=10)
        tk.Button(root, text="Browse", command=self.browse).grid(row=0, column=2, padx=10, pady=10)

        # Style row
        tk.Label(root, text="Position:").grid(row=1, column=0, padx=10, pady=10, sticky="w")
        self.style_var = tk.StringVar(value="Fill")
        style_menu = ttk.Combobox(
            root, textvariable=self.style_var,
            values=list(WALLPAPER_STYLES.keys()),
            state="readonly", width=15
        )
        style_menu.grid(row=1, column=1, padx=5, pady=10, sticky="w")

        # Apply button
        tk.Button(root, text="Set Wallpaper", command=self.apply, width=20).grid(
            row=2, column=0, columnspan=3, pady=20
        )

        # Status label
        self.status = tk.Label(root, text="", fg="green")
        self.status.grid(row=3, column=0, columnspan=3)

    def browse(self):
        path = filedialog.askopenfilename(
            title="Pick an image",
            filetypes=[("Images", "*.jpg *.jpeg *.png *.bmp *.gif *.webp"), ("All files", "*.*")]
        )
        if path:
            self.image_path.set(path)

    def apply(self):
        path = self.image_path.get().strip('"')
        if not path:
            messagebox.showwarning("No image", "Please choose an image first.")
            return
        if not os.path.isfile(path):
            messagebox.showerror("Not found", f"File does not exist:\n{path}")
            return
        try:
            set_wallpaper(path, self.style_var.get())
            self.status.config(text=f"Applied '{self.style_var.get()}' ✔")
        except Exception as e:
            messagebox.showerror("Error", str(e))


if __name__ == "__main__":
    root = tk.Tk()
    app = WallpaperTool(root)
    root.mainloop()
