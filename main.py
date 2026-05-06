import tkinter as tk
from ui.list_materials_window import ListMaterialsWindow

if __name__ == '__main__':
    root = tk.Tk()
    app = ListMaterialsWindow(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()
    