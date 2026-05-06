import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os
import math
import shutil
from PIL import Image, ImageTk
from ui.styles import *

class EditMaterialWindow:
    def __init__(self, parent, db, material_id, refresh_callback):
        self.db = db
        self.material_id = material_id
        self.refresh_callback = refresh_callback
        self.image_path = None

        self.window = tk.Toplevel(parent)
        self.window.title("Редактирование материала" if material_id else "Добавление материала")
        self.window.geometry("750x650")
        header = tk.Frame(self.window, bg=BG_MAIN)
        header.pack(fill=tk.X)
        logo = tk.PhotoImage(file='resources/logo.png')
        logo_label = tk.Label(header, image=logo, bg=BG_MAIN)
        logo_label.image = logo
        logo_label.pack(side=tk.LEFT, padx=5, pady=5)
        tk.Label(header, text="Материал", font=("Verdana", 14, "bold"), bg=BG_MAIN, fg=ACCENT).pack(side=tk.LEFT)
        self.window.configure(bg=BG_MAIN)
        self.window.minsize(700, 600)

        main_frame = tk.Frame(self.window, bg=BG_MAIN)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        left_frame = tk.Frame(main_frame, bg=BG_MAIN)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        row_idx = 0
        tk.Label(left_frame, text="Наименование:", bg=BG_MAIN, font=FONT).grid(row=row_idx, column=0, sticky="e", padx=5, pady=2)
        self.name_var = tk.StringVar()
        tk.Entry(left_frame, textvariable=self.name_var, font=FONT).grid(row=row_idx, column=1, sticky="we", padx=5, pady=2)
        row_idx += 1

        tk.Label(left_frame, text="Тип материала:", bg=BG_MAIN, font=FONT).grid(row=row_idx, column=0, sticky="e", padx=5, pady=2)
        self.type_combo = ttk.Combobox(left_frame, state="readonly", font=FONT)
        self.type_combo.grid(row=row_idx, column=1, sticky="we", padx=5, pady=2)
        self.load_types()
        row_idx += 1

        tk.Label(left_frame, text="Количество:", bg=BG_MAIN, font=FONT).grid(row=row_idx, column=0, sticky="e", padx=5, pady=2)
        self.quantity_var = tk.StringVar()
        tk.Entry(left_frame, textvariable=self.quantity_var, font=FONT).grid(row=row_idx, column=1, sticky="we", padx=5, pady=2)
        row_idx += 1

        tk.Label(left_frame, text="Ед. измерения:", bg=BG_MAIN, font=FONT).grid(row=row_idx, column=0, sticky="e", padx=5, pady=2)
        self.unit_var = tk.StringVar()
        tk.Entry(left_frame, textvariable=self.unit_var, font=FONT).grid(row=row_idx, column=1, sticky="we", padx=5, pady=2)
        row_idx += 1

        tk.Label(left_frame, text="Кол-во в упаковке:", bg=BG_MAIN, font=FONT).grid(row=row_idx, column=0, sticky="e", padx=5, pady=2)
        self.package_var = tk.StringVar()
        tk.Entry(left_frame, textvariable=self.package_var, font=FONT).grid(row=row_idx, column=1, sticky="we", padx=5, pady=2)
        row_idx += 1

        tk.Label(left_frame, text="Мин. количество:", bg=BG_MAIN, font=FONT).grid(row=row_idx, column=0, sticky="e", padx=5, pady=2)
        self.min_qty_var = tk.StringVar()
        tk.Entry(left_frame, textvariable=self.min_qty_var, font=FONT).grid(row=row_idx, column=1, sticky="we", padx=5, pady=2)
        row_idx += 1

        tk.Label(left_frame, text="Цена за единицу:", bg=BG_MAIN, font=FONT).grid(row=row_idx, column=0, sticky="e", padx=5, pady=2)
        self.price_var = tk.StringVar()
        tk.Entry(left_frame, textvariable=self.price_var, font=FONT).grid(row=row_idx, column=1, sticky="we", padx=5, pady=2)
        row_idx += 1

        tk.Label(left_frame, text="Описание:", bg=BG_MAIN, font=FONT).grid(row=row_idx, column=0, sticky="ne", padx=5, pady=2)
        self.desc_text = tk.Text(left_frame, height=4, font=FONT)
        self.desc_text.grid(row=row_idx, column=1, sticky="we", padx=5, pady=2)
        row_idx += 1

        tk.Label(left_frame, text="Изображение:", bg=BG_MAIN, font=FONT).grid(row=row_idx, column=0, sticky="e", padx=5, pady=2)
        img_frame = tk.Frame(left_frame, bg=BG_MAIN)
        img_frame.grid(row=row_idx, column=1, sticky="w", padx=5, pady=2)
        self.img_label = tk.Label(img_frame, bg=BG_MAIN, text="Нет изображения")
        self.img_label.pack(side=tk.LEFT)
        tk.Button(img_frame, text="Загрузить", command=self.load_image, bg=BG_SECONDARY, font=FONT).pack(side=tk.LEFT, padx=5)

        left_frame.columnconfigure(1, weight=1)

        right_frame = tk.Frame(main_frame, bg=BG_MAIN)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10)

        tk.Label(right_frame, text="Поставщики:", bg=BG_MAIN, font=FONT_BOLD).pack(anchor="w")
        supplier_list_frame = tk.Frame(right_frame, bg=BG_MAIN)
        supplier_list_frame.pack(fill=tk.BOTH, expand=True)

        self.supplier_listbox = tk.Listbox(supplier_list_frame, font=FONT)
        self.supplier_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        sup_scroll = tk.Scrollbar(supplier_list_frame, command=self.supplier_listbox.yview)
        sup_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.supplier_listbox.config(yscrollcommand=sup_scroll.set)

        sup_btn_frame = tk.Frame(right_frame, bg=BG_MAIN)
        sup_btn_frame.pack(fill=tk.X, pady=5)
        tk.Button(sup_btn_frame, text="Добавить", command=self.add_supplier, bg=BG_SECONDARY, font=FONT).pack(side=tk.LEFT, padx=2)
        tk.Button(sup_btn_frame, text="Удалить", command=self.remove_supplier, bg=BG_SECONDARY, font=FONT).pack(side=tk.LEFT, padx=2)

        self.cost_label = tk.Label(right_frame, text="Стоимость мин. партии: 0.00", bg=BG_MAIN, font=FONT)
        self.cost_label.pack(pady=5)

        bottom_frame = tk.Frame(self.window, bg=BG_MAIN)
        bottom_frame.pack(fill=tk.X, padx=10, pady=10)
        tk.Button(bottom_frame, text="Сохранить", command=self.save, bg=ACCENT, fg="white", font=FONT_BOLD).pack(side=tk.LEFT, padx=5)
        tk.Button(bottom_frame, text="Удалить", command=self.delete, bg="#B00020", fg="white", font=FONT).pack(side=tk.LEFT, padx=5)
        tk.Button(bottom_frame, text="Отмена", command=self.window.destroy, bg=BG_SECONDARY, font=FONT).pack(side=tk.RIGHT, padx=5)

        if material_id:
            self.load_material()

    def load_types(self):
        types = self.db.get_material_types()
        self.type_map = {name: tid for tid, name in types}
        self.type_combo['values'] = list(self.type_map.keys())
        if self.type_map:
            self.type_combo.current(0)

    def load_material(self):
        data = self.db.get_material_by_id(self.material_id)
        if not data:
            return
        self.name_var.set(data[1])
        type_name = data[3]
        if type_name in self.type_map:
            self.type_combo.set(type_name)
        self.quantity_var.set(str(data[4]))
        self.min_qty_var.set(str(data[5]))
        self.unit_var.set(data[6])
        self.package_var.set(str(data[7]))
        self.price_var.set(str(data[8]))
        self.desc_text.insert("1.0", data[9] or "")
        self.image_path = data[10]
        self.show_image_preview()

        suppliers = self.db.get_suppliers_for_material(self.material_id)
        for sup in suppliers:
            self.supplier_listbox.insert(tk.END, f"{sup[0]}: {sup[1]}")
        self.calculate_min_purchase_cost()

    def show_image_preview(self):
        if not self.image_path or self.image_path == "picture.png":
            base_path = os.path.join("resources", "picture.png")
        else:
            base_path = os.path.join("materials", self.image_path)
        try:
            img = Image.open(base_path)
            img = img.resize((100, 80), Image.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            self.img_label.config(image=photo, text="")
            self.img_label.image = photo
        except Exception:
            self.img_label.config(image="", text="Нет изобр.")

    def load_image(self):
        file_path = filedialog.askopenfilename(filetypes=[("Images", "*.png;*.jpg;*.jpeg;*.gif")])
        if file_path:
            filename = os.path.basename(file_path)
            dest = os.path.join("materials", filename)
            if not os.path.exists(dest):
                shutil.copy(file_path, dest)
            self.image_path = filename
            self.show_image_preview()

    def add_supplier(self):
        suppliers = self.db.get_all_suppliers()
        if not suppliers:
            messagebox.showinfo("Информация", "Нет доступных поставщиков.")
            return

        dialog = tk.Toplevel(self.window)
        dialog.title("Выберите поставщика")
        dialog.geometry("300x400")
        dialog.configure(bg=BG_MAIN)

        search_var = tk.StringVar()
        tk.Entry(dialog, textvariable=search_var, font=FONT).pack(fill=tk.X, padx=5, pady=5)

        listbox = tk.Listbox(dialog, font=FONT)
        listbox.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        all_suppliers = {f"{s[0]}: {s[1]}": s[0] for s in suppliers}
        self.supplier_map = all_suppliers
        for name in all_suppliers:
            listbox.insert(tk.END, name)

        def update_list(*args):
            search = search_var.get().lower()
            listbox.delete(0, tk.END)
            for name in all_suppliers:
                if search in name.lower():
                    listbox.insert(tk.END, name)
        search_var.trace_add("write", update_list)

        def select():
            selected = listbox.curselection()
            if selected:
                name = listbox.get(selected[0])
                sup_id = all_suppliers[name]
                existing = list(self.supplier_listbox.get(0, tk.END))
                if name not in existing:
                    self.supplier_listbox.insert(tk.END, name)
                dialog.destroy()

        tk.Button(dialog, text="Выбрать", command=select, bg=ACCENT, fg="white", font=FONT_BOLD).pack(pady=5)

    def remove_supplier(self):
        selected = self.supplier_listbox.curselection()
        if selected:
            self.supplier_listbox.delete(selected[0])

    def calculate_min_purchase_cost(self):
        try:
            quantity = float(self.quantity_var.get() or 0)
            min_qty = float(self.min_qty_var.get() or 0)
            package = float(self.package_var.get() or 1)
            price = float(self.price_var.get() or 0)
        except ValueError:
            self.cost_label.config(text="Стоимость мин. партии: 0.00")
            return
        if quantity < min_qty and price > 0 and package > 0:
            diff = min_qty - quantity
            packages_needed = math.ceil(diff / package)
            cost = packages_needed * package * price
            self.cost_label.config(text=f"Стоимость мин. партии: {cost:.2f}")
        else:
            self.cost_label.config(text="Стоимость мин. партии: 0.00")

    def validate(self):
        try:
            quantity = float(self.quantity_var.get())
            min_qty = float(self.min_qty_var.get())
            price = float(self.price_var.get())
            package = float(self.package_var.get())
            if quantity < 0 or min_qty < 0 or price < 0 or package <= 0:
                raise ValueError
            if not self.name_var.get().strip():
                raise ValueError
        except ValueError:
            messagebox.showerror("Ошибка", "Некорректные значения полей.")
            return False
        return True

    def save(self):
        if not self.validate():
            return
        data = {
            'name': self.name_var.get().strip(),
            'material_type_id': self.type_map[self.type_combo.get()],
            'quantity': float(self.quantity_var.get()),
            'min_quantity': float(self.min_qty_var.get()),
            'unit': self.unit_var.get(),
            'package_quantity': float(self.package_var.get()),
            'price': float(self.price_var.get()),
            'description': self.desc_text.get("1.0", tk.END).strip(),
            'image': self.image_path if self.image_path else "picture.png"
        }
        if self.material_id:
            self.db.update_material(self.material_id, data)
        else:
            self.material_id = self.db.insert_material(data)

        self.update_suppliers()
        self.refresh_callback()
        self.window.destroy()

    def update_suppliers(self):
        existing = self.db.get_suppliers_for_material(self.material_id)
        existing_ids = [s[0] for s in existing]
        new_names = list(self.supplier_listbox.get(0, tk.END))
        new_ids = []
        for name in new_names:
            sup_id = int(name.split(":")[0])
            new_ids.append(sup_id)
        for sup_id in existing_ids:
            if sup_id not in new_ids:
                self.db.remove_supplier_from_material(self.material_id, sup_id)
        for sup_id in new_ids:
            if sup_id not in existing_ids:
                self.db.add_supplier_to_material(self.material_id, sup_id)

    def delete(self):
        if not messagebox.askyesno("Подтверждение", "Удалить материал?"):
            return
        if self.material_id:
            if not self.db.delete_material(self.material_id):
                messagebox.showerror("Ошибка", "Материал используется в продукции.")
                return
        self.refresh_callback()
        self.window.destroy()
        