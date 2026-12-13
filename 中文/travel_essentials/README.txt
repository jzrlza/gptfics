Travel Essentials
=================
Run:      python app.py        (Python 3.8+, tkinter is included on Windows/macOS installers)
Linux:    sudo apt install python3-tk
Optional: pip install pillow   (needed for JPG / WEBP images; PNG and GIF work without it)

items.py     your categories and items - edit this, then press F5 in the app
images/      pictures, referenced by file name (each item can list several)
packed.json  created automatically, remembers what you ticked

Pictures: use the arrow buttons, or Left / Right keys on the item list.
Tick an item: click its box, press Space, or use "Mark as packed".
Note: ticks are saved by category + item name, so renaming an item unticks it.
