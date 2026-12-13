"""Travel Essentials - a packing checklist GUI. Edit items.py to change the list.

Run:  python app.py
Optional (for JPG / WEBP images and smooth resizing):  pip install pillow
"""

import json
import runpy
import tkinter as tk
import traceback
from pathlib import Path
from tkinter import messagebox, ttk

try:
    from PIL import Image, ImageOps, ImageTk
except ImportError:  # the app still works with PNG / GIF images
    Image = None

# Everything is relative to this file, so the folder can be moved anywhere.
BASE_DIR = Path(__file__).resolve().parent
ITEMS_FILE = BASE_DIR / "items.py"
IMAGE_DIR = BASE_DIR / "images"
STATE_FILE = BASE_DIR / "packed.json"

ALL = "All items"
IMAGE_MAX = (360, 270)
TICKED, UNTICKED = "☑", "☐"


def load_categories():
    """Read items.py fresh each time so edits show up on reload."""
    categories = runpy.run_path(str(ITEMS_FILE))["CATEGORIES"]
    for category, items in categories.items():
        names = [entry["name"] for entry in items]
        duplicates = sorted({n for n in names if names.count(n) > 1})
        if duplicates:
            raise ValueError(f"Duplicate items in '{category}': {', '.join(duplicates)}")
    return categories


def key_of(category, entry):
    return f"{category}/{entry['name']}"


class TravelApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Travel Essentials")
        self.geometry("1040x640")
        self.minsize(940, 600)

        self.categories = {}
        self.packed = self.load_state()
        self.rows = {}          # tree row id -> (category, item)
        self.photo = None       # keep a reference or Tk drops the image
        self.images = []        # file names for the current item
        self.image_index = 0
        self.current = None     # (category, item) shown on the right

        self.build_ui()
        self.reload_items()

    # ---------- layout ----------
    def build_ui(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Treeview", rowheight=30)
        style.configure("Title.TLabel", font=("TkDefaultFont", 16, "bold"))

        top = ttk.Frame(self, padding=(12, 10))
        top.pack(fill="x")
        ttk.Label(top, text="Search").pack(side="left")
        self.search = tk.StringVar()
        self.search.trace_add("write", lambda *_: self.show_items())
        ttk.Entry(top, textvariable=self.search, width=26).pack(side="left", padx=(6, 16))
        self.progress = ttk.Progressbar(top, length=180)
        self.progress.pack(side="left")
        self.progress_text = ttk.Label(top)
        self.progress_text.pack(side="left", padx=8)
        ttk.Button(top, text="Clear ticks", command=self.clear_ticks).pack(side="right")
        ttk.Button(top, text="Reload list (F5)", command=self.reload_items).pack(side="right", padx=6)
        self.bind("<F5>", lambda _: self.reload_items())

        panes = ttk.Panedwindow(self, orient="horizontal")
        panes.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        self.category_list = tk.Listbox(panes, width=22, activestyle="none",
                                        exportselection=False, borderwidth=0,
                                        font=("TkDefaultFont", 11))
        self.category_list.bind("<<ListboxSelect>>", lambda _: self.show_items())
        panes.add(self.category_list, weight=1)

        self.tree = ttk.Treeview(panes, show="tree", selectmode="browse")
        self.tree.column("#0", width=290)
        self.tree.bind("<<TreeviewSelect>>", self.on_item_select)
        self.tree.bind("<Button-1>", self.on_tree_click)
        self.tree.bind("<space>", lambda _: self.toggle_packed())
        self.tree.bind("<Left>", lambda _: self.change_image(-1))
        self.tree.bind("<Right>", lambda _: self.change_image(1))
        panes.add(self.tree, weight=2)

        detail = ttk.Frame(panes, padding=(14, 0, 0, 0), width=390)
        panes.add(detail, weight=2)
        self.name_label = ttk.Label(detail, style="Title.TLabel", wraplength=370)
        self.name_label.pack(anchor="w")
        # Fixed height, so the controls don't jump between pictures of different shapes.
        holder = ttk.Frame(detail, height=IMAGE_MAX[1] + 10)
        holder.pack(fill="x", pady=(10, 4))
        holder.pack_propagate(False)
        self.image_label = ttk.Label(holder, anchor="center", justify="center")
        self.image_label.pack(fill="both", expand=True)

        gallery = ttk.Frame(detail)
        gallery.pack(pady=(0, 10))
        self.prev_button = ttk.Button(gallery, text="\u25C0", width=4,
                                      command=lambda: self.change_image(-1))
        self.prev_button.pack(side="left")
        self.counter = ttk.Label(gallery, width=9, anchor="center")
        self.counter.pack(side="left")
        self.next_button = ttk.Button(gallery, text="\u25B6", width=4,
                                      command=lambda: self.change_image(1))
        self.next_button.pack(side="left")

        buttons = ttk.Frame(detail)
        buttons.pack(side="bottom", fill="x", pady=(10, 0))
        self.pack_button = ttk.Button(buttons, command=self.toggle_packed)
        self.pack_button.pack(side="left")

        self.description = tk.Text(detail, wrap="word", height=5, width=40, borderwidth=0,
                                   background=style.lookup("TFrame", "background"),
                                   highlightthickness=0, font=("TkDefaultFont", 11))
        self.description.pack(fill="both", expand=True)

    # ---------- data ----------
    def load_state(self):
        try:
            return set(json.loads(STATE_FILE.read_text(encoding="utf-8")))
        except (OSError, ValueError):
            return set()

    def save_state(self):
        try:
            STATE_FILE.write_text(json.dumps(sorted(self.packed), ensure_ascii=False, indent=2),
                                  encoding="utf-8")
        except OSError as error:
            messagebox.showwarning("Could not save", str(error))

    def reload_items(self):
        try:
            categories = load_categories()
        except Exception:
            # Keep the old list on screen and show what is wrong in items.py.
            messagebox.showerror("Problem in items.py", traceback.format_exc(limit=-2))
            return
        previous = self.selected_category()
        self.categories = categories
        self.refresh_categories(previous)
        self.show_items()

    # ---------- categories and items ----------
    def selected_category(self):
        selection = self.category_list.curselection()
        if not selection:
            return ALL
        return ([ALL] + list(self.categories))[selection[0]]

    def refresh_categories(self, select):
        names = [ALL] + list(self.categories)
        self.category_list.delete(0, "end")
        total = done = 0
        for category, items in self.categories.items():
            count = sum(key_of(category, i) in self.packed for i in items)
            total += len(items)
            done += count
        for name in names:
            if name == ALL:
                self.category_list.insert("end", f" {ALL}  ({done}/{total})")
            else:
                items = self.categories[name]
                count = sum(key_of(name, i) in self.packed for i in items)
                self.category_list.insert("end", f" {name}  ({count}/{len(items)})")
        index = names.index(select) if select in names else 0
        self.category_list.selection_set(index)
        self.progress.configure(maximum=max(total, 1), value=done)
        self.progress_text.configure(text=f"{done} of {total} packed")

    def row_text(self, category, entry):
        box = TICKED if key_of(category, entry) in self.packed else UNTICKED
        return f"{box}  {entry['name']}"

    def show_items(self):
        chosen = self.selected_category()
        query = self.search.get().strip().lower()
        keep = self.current and key_of(*self.current)
        self.tree.delete(*self.tree.get_children())
        self.rows.clear()
        for category, items in self.categories.items():
            # A search looks through every category.
            if not query and chosen not in (ALL, category):
                continue
            for entry in items:
                if query not in f"{entry['name']} {entry['description']}".lower():
                    continue
                row = self.tree.insert("", "end", text=self.row_text(category, entry))
                self.rows[row] = (category, entry)
        if not self.rows:
            self.show_detail(None)
            return
        row = next((r for r, v in self.rows.items() if key_of(*v) == keep), next(iter(self.rows)))
        self.tree.selection_set(row)
        self.tree.focus(row)
        self.tree.see(row)
        self.show_detail(self.rows[row])

    def on_item_select(self, _event=None):
        selection = self.tree.selection()
        if selection:
            self.show_detail(self.rows[selection[0]])

    def on_tree_click(self, event):
        row = self.tree.identify_row(event.y)
        # Clicking the box at the start of a row ticks it.
        if row and event.x < 34:
            self.tree.selection_set(row)
            self.tree.focus(row)
            self.show_detail(self.rows[row])
            self.toggle_packed()
            return "break"

    def toggle_packed(self):
        if not self.current:
            return
        key = key_of(*self.current)
        self.packed ^= {key}
        self.save_state()
        for row, value in self.rows.items():
            if key_of(*value) == key:
                self.tree.item(row, text=self.row_text(*value))
        self.refresh_categories(self.selected_category())
        self.update_pack_button()

    def clear_ticks(self):
        if messagebox.askyesno("Clear ticks", "Untick every item?"):
            self.packed.clear()
            self.save_state()
            self.refresh_categories(self.selected_category())
            self.show_items()

    # ---------- detail panel ----------
    def show_detail(self, selected):
        self.current = selected
        entry = selected[1] if selected else None
        self.name_label.configure(text=entry["name"] if entry else "No matching items")
        self.images = entry["images"] if entry else []
        self.image_index = 0
        self.show_image()

        text = (entry["description"] or "No description.") if entry else ""
        self.description.configure(state="normal")
        self.description.delete("1.0", "end")
        self.description.insert("1.0", text)
        self.description.configure(state="disabled")

        self.update_pack_button()

    def update_pack_button(self):
        if not self.current:
            self.pack_button.configure(text="Mark as packed")
            self.pack_button.state(["disabled"])
            return
        done = key_of(*self.current) in self.packed
        self.pack_button.configure(text="Unpack" if done else "Mark as packed")
        self.pack_button.state(["!disabled"])

    # ---------- images ----------
    def change_image(self, step):
        if len(self.images) > 1:
            self.image_index = (self.image_index + step) % len(self.images)
            self.show_image()

    def show_image(self):
        self.photo = None
        message = "No image"
        if self.images:
            filename = self.images[self.image_index]
            path = IMAGE_DIR / filename
            try:
                if not path.is_file():
                    message = f"Image not found:\nimages/{filename}"
                elif Image:
                    with Image.open(path) as source:
                        picture = ImageOps.exif_transpose(source)  # fix rotated phone photos
                        picture.thumbnail(IMAGE_MAX)
                        self.photo = ImageTk.PhotoImage(picture)
                else:
                    photo = tk.PhotoImage(file=str(path))
                    factor = max(1, -(-photo.width() // IMAGE_MAX[0]),
                                 -(-photo.height() // IMAGE_MAX[1]))
                    self.photo = photo.subsample(factor)
            except Exception:
                message = f"Cannot show images/{filename}\n(for JPG/WEBP: pip install pillow)"
        self.image_label.configure(image=self.photo or "", text="" if self.photo else message)

        count = len(self.images)
        self.counter.configure(text=f"{self.image_index + 1} of {count}" if count else "")
        for button in (self.prev_button, self.next_button):
            button.state(["!disabled"] if count > 1 else ["disabled"])


if __name__ == "__main__":
    TravelApp().mainloop()
