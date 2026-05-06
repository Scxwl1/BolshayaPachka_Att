import tkinter as tk
from tkinter import ttk, messagebox
from db.db_manager import DBManager
from ui.styles import *

class ListMaterialsWindow:
    def __init__(self, root):
        self.root = root
        self.db = DBManager()
        self.db.connect()
        self.current_page = 1
        self.per_page = 15
        self.sort_field = "m.name"
        self.sort_dir = "ASC"
        self.filter_type_id = None
        self.search_text = ""
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        self.root.title("Большая пачка – Список материалов")
        self.root.configure(bg=BG_MAIN)
        self.root.minsize(900, 600)
        header = tk.Frame(self.root, bg=BG_MAIN)
        header.pack(fill=tk.X)
        logo = tk.PhotoImage(file='resources/logo.png')
        logo_label = tk.Label(header, image=logo, bg=BG_MAIN)
        logo_label.image = logo
        logo_label.pack(side=tk.LEFT, padx=5, pady=5)
        tk.Label(header, text="Материалы", font=("Verdana", 14, "bold"), bg=BG_MAIN, fg=ACCENT).pack(side=tk.LEFT)
        top_frame = tk.Frame(self.root, bg=BG_MAIN)
        top_frame.pack(fill=tk.X, padx=10, pady=5)

        tk.Label(top_frame, text="Поиск:", bg=BG_MAIN, font=FONT).pack(side=tk.LEFT)
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *a: self.on_search_change())
        tk.Entry(top_frame, textvariable=self.search_var, font=FONT).pack(side=tk.LEFT, padx=5)

        tk.Label(top_frame, text="Сортировка:", bg=BG_MAIN, font=FONT).pack(side=tk.LEFT, padx=(20,0))
        self.sort_combo = ttk.Combobox(top_frame, values=["Наименование", "Остаток", "Стоимость"], state="readonly", font=FONT, width=15)
        self.sort_combo.current(0)
        self.sort_combo.pack(side=tk.LEFT, padx=5)
        self.sort_combo.bind("<<ComboboxSelected>>", self.on_sort_change)

        self.sort_dir_btn = tk.Button(top_frame, text="↑", command=self.toggle_sort_dir, bg=BG_SECONDARY, font=FONT)
        self.sort_dir_btn.pack(side=tk.LEFT, padx=5)

        tk.Label(top_frame, text="Фильтр:", bg=BG_MAIN, font=FONT).pack(side=tk.LEFT, padx=(20,0))
        self.filter_combo = ttk.Combobox(top_frame, state="readonly", font=FONT, width=20)
        self.filter_combo.pack(side=tk.LEFT, padx=5)
        self.filter_combo.bind("<<ComboboxSelected>>", self.on_filter_change)
        self.load_filter_values()

        self.count_label = tk.Label(self.root, text="0 из 0", bg=BG_MAIN, font=FONT)
        self.count_label.pack()

        columns = ("id", "name", "type", "quantity", "min_quantity", "unit", "package", "price")
        self.tree = ttk.Treeview(self.root, columns=columns, show="headings", selectmode="extended")
        self.tree.heading("id", text="ID")
        self.tree.heading("name", text="Наименование")
        self.tree.heading("type", text="Тип")
        self.tree.heading("quantity", text="Остаток")
        self.tree.heading("min_quantity", text="Мин. кол-во")
        self.tree.heading("unit", text="Ед. изм.")
        self.tree.heading("package", text="В упаковке")
        self.tree.heading("price", text="Цена")
        self.tree.column("id", width=30, anchor="center")
        self.tree.column("quantity", width=80, anchor="center")
        self.tree.column("min_quantity", width=80, anchor="center")
        self.tree.column("package", width=80, anchor="center")
        self.tree.column("price", width=80, anchor="center")

        self.tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        self.tree.tag_configure("low", background=ROW_COLOR_LOW)
        self.tree.tag_configure("over", background=ROW_COLOR_OVERSTOCK)
        self.tree.bind("<Double-1>", self.on_edit_material)

        btn_frame = tk.Frame(self.root, bg=BG_MAIN)
        btn_frame.pack(fill=tk.X, padx=10, pady=5)

        self.add_btn = tk.Button(btn_frame, text="Добавить материал", command=self.on_add_material, bg=ACCENT, fg="white", font=FONT_BOLD)
        self.add_btn.pack(side=tk.LEFT)

        self.change_min_btn = tk.Button(btn_frame, text="Изменить минимальное количество", command=self.on_change_min, bg=BG_SECONDARY, font=FONT)
        self.change_min_btn.pack(side=tk.LEFT, padx=10)
        self.change_min_btn.pack_forget()

        self.tree.bind("<<TreeviewSelect>>", self.on_selection_change)

        page_frame = tk.Frame(self.root, bg=BG_MAIN)
        page_frame.pack(fill=tk.X, padx=10, pady=5)

        self.prev_btn = tk.Button(page_frame, text="← Назад", command=self.prev_page, bg=BG_SECONDARY, font=FONT)
        self.prev_btn.pack(side=tk.LEFT)
        self.page_numbers_frame = tk.Frame(page_frame, bg=BG_MAIN)
        self.page_numbers_frame.pack(side=tk.LEFT, padx=10)
        self.next_btn = tk.Button(page_frame, text="Вперед →", command=self.next_page, bg=BG_SECONDARY, font=FONT)
        self.next_btn.pack(side=tk.LEFT)

    def load_filter_values(self):
        types = self.db.get_material_types()
        values = ["Все типы"] + [t[1] for t in types]
        self.filter_combo["values"] = values
        self.filter_combo.current(0)

    def load_data(self):
        sort_map = {"Наименование": "m.name", "Остаток": "m.quantity", "Стоимость": "m.price"}
        sort_col = sort_map.get(self.sort_combo.get(), "m.name")
        rows, total = self.db.get_materials_page(self.current_page, self.per_page, sort_col, self.sort_dir,
                                                 self.filter_type_id, self.search_text)
        self.tree.delete(*self.tree.get_children())
        for row in rows:
            item_id = row[0]
            quantity = row[4]
            min_q = row[5]
            tags = ()
            if quantity < min_q:
                tags = ("low",)
            elif quantity >= 3 * min_q:
                tags = ("over",)
            self.tree.insert("", tk.END, values=row, tags=tags)
        displayed = len(rows)
        self.count_label.config(text=f"{displayed} из {total}")
        self.total_pages = (total + self.per_page - 1) // self.per_page
        self.update_page_buttons()

    def update_page_buttons(self):
        for widget in self.page_numbers_frame.winfo_children():
            widget.destroy()
        for p in range(1, self.total_pages + 1):
            btn = tk.Button(self.page_numbers_frame, text=str(p), width=3,
                            command=lambda page=p: self.go_to_page(page),
                            bg=BG_MAIN, font=FONT)
            if p == self.current_page:
                btn.config(bg=ACCENT, fg="white")
            btn.pack(side=tk.LEFT, padx=1)

    def go_to_page(self, page):
        self.current_page = page
        self.load_data()

    def prev_page(self):
        if self.current_page > 1:
            self.current_page -= 1
            self.load_data()

    def next_page(self):
        if self.current_page < self.total_pages:
            self.current_page += 1
            self.load_data()

    def on_search_change(self):
        self.search_text = self.search_var.get()
        self.current_page = 1
        self.load_data()

    def on_sort_change(self, event=None):
        self.current_page = 1
        self.load_data()

    def toggle_sort_dir(self):
        self.sort_dir = "DESC" if self.sort_dir == "ASC" else "ASC"
        self.sort_dir_btn.config(text="↓" if self.sort_dir == "DESC" else "↑")
        self.current_page = 1
        self.load_data()

    def on_filter_change(self, event=None):
        selected = self.filter_combo.get()
        if selected == "Все типы":
            self.filter_type_id = None
        else:
            types = self.db.get_material_types()
            for t_id, t_name in types:
                if t_name == selected:
                    self.filter_type_id = t_id
                    break
        self.current_page = 1
        self.load_data()

    def on_selection_change(self, event=None):
        selected = self.tree.selection()
        if len(selected) >= 2:
            self.change_min_btn.pack(side=tk.LEFT, padx=10)
        else:
            self.change_min_btn.pack_forget()

    def on_change_min(self):
        selected = self.tree.selection()
        if not selected:
            return
        ids = [self.tree.item(i)['values'][0] for i in selected]
        max_min = 0
        for i in selected:
            val = float(self.tree.item(i)['values'][5])
            if val > max_min:
                max_min = val

        dialog = tk.Toplevel(self.root)
        dialog.title("Изменить минимальное количество")
        dialog.geometry("300x150")
        dialog.configure(bg=BG_MAIN)
        tk.Label(dialog, text="Новое минимальное количество:", bg=BG_MAIN, font=FONT).pack(pady=10)
        entry = tk.Entry(dialog, font=FONT)
        entry.insert(0, str(max_min))
        entry.pack(pady=5)
        def apply():
            try:
                new_min = float(entry.get())
                self.db.update_materials_min_quantity(ids, new_min)
                dialog.destroy()
                self.load_data()
            except ValueError:
                messagebox.showerror("Ошибка", "Введите корректное число.")
        tk.Button(dialog, text="Изменить", command=apply, bg=ACCENT, fg="white", font=FONT_BOLD).pack(pady=10)

    def on_add_material(self):
        self.open_edit_window()

    def on_edit_material(self, event=None):
        selected = self.tree.selection()
        if selected:
            item_id = self.tree.item(selected[0])['values'][0]
            self.open_edit_window(material_id=item_id)

        def open_edit_window(self, material_id=None):
        if hasattr(self, 'edit_window') and self.edit_window is not None and self.edit_window.winfo_exists():
            messagebox.showwarning("Внимание", "Окно редактирования уже открыто.")
            return
        from ui.edit_material_window import EditMaterialWindow
        self.edit_window = EditMaterialWindow(self.root, self.db, material_id, self.load_data)

    def on_closing(self):
        self.db.close()
        self.root.destroy()
        