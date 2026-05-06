import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import csv
from db.db_manager import DBManager
from utils.cleaners import extract_number, parse_quantity, parse_date, parse_rating

def import_all():
    db = DBManager()
    db.connect()
    db.create_schema()

    insert_material_type(db)
    import_suppliers_from_txt(db)
    import_materials_from_csv(db)
    import_materialsupplier_from_csv(db)

    db.close()
    print("Импорт завершён.")

def insert_material_type(db):
    types = ['Гранулы', 'Краски', 'Нитки']
    for t in types:
        db.execute_update("INSERT OR IGNORE INTO MaterialType (name) VALUES (?)", (t,))

def import_suppliers_from_txt(db):
    path = os.path.join(os.path.dirname(__file__), '..', 'supplier_k_import.txt')
    if not os.path.exists(path):
        print(f"Файл {path} не найден")
        return
    with open(path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    if len(lines) < 2:
        return
    for line in lines[1:]:
        parts = [p.strip() for p in line.split(',')]
        if len(parts) < 5:
            continue
        name = parts[0]
        sup_type = parts[1]
        inn = parts[2].strip()
        rating_str = parts[3]
        start_date_str = parts[4]
        rating = parse_rating(rating_str)
        start_date = parse_date(start_date_str)
        db.execute_update(
            "INSERT OR IGNORE INTO Supplier (name, type, inn, rating, start_date) VALUES (?,?,?,?,?)",
            (name, sup_type, inn, rating, start_date)
        )

def import_materials_from_csv(db):
    path = os.path.join(os.path.dirname(__file__), '..', 'materials_k_import.csv')
    if not os.path.exists(path):
        print(f"Файл {path} не найден")
        return
    with open(path, 'r', encoding='utf-8-sig') as f:
        reader = csv.reader(f, delimiter=';')
        header = next(reader)
        for row in reader:
            if len(row) < 8:
                continue
            name = row[0].strip()
            type_name = row[1].strip()
            raw_image = row[2].strip()
            if raw_image in ('не указано', 'отсутствует', 'нет'):
                image = 'picture.png'
            else:
                image = os.path.basename(raw_image)
            price = extract_number(row[3])
            quantity = parse_quantity(row[4])
            min_qty = extract_number(row[5])
            package_qty = extract_number(row[6])
            unit = row[7].strip()

            cur = db.execute_query("SELECT id FROM MaterialType WHERE name=?", (type_name,))
            type_row = cur.fetchone()
            if not type_row:
                continue
            type_id = type_row[0]

            db.execute_update(
                """INSERT INTO Material (name, material_type_id, quantity, min_quantity, unit, package_quantity, price, description, image)
                   VALUES (?,?,?,?,?,?,?,?,?)""",
                (name, type_id, quantity, min_qty, unit, package_qty, price, '', image)
            )

def import_materialsupplier_from_csv(db):
    path = os.path.join(os.path.dirname(__file__), '..', 'materialsupplier_k_import.csv')
    if not os.path.exists(path):
        print(f"Файл {path} не найден")
        return
    with open(path, 'r', encoding='utf-8-sig') as f:
        reader = csv.reader(f)
        header = next(reader)
        for row in reader:
            if len(row) < 2:
                continue
            material_name = row[0].strip()
            supplier_name = row[1].strip()
            cur_mat = db.execute_query("SELECT id FROM Material WHERE name=?", (material_name,))
            mat_row = cur_mat.fetchone()
            cur_sup = db.execute_query("SELECT id FROM Supplier WHERE name=?", (supplier_name,))
            sup_row = cur_sup.fetchone()
            if mat_row and sup_row:
                db.execute_update(
                    "INSERT OR IGNORE INTO MaterialSupplier (material_id, supplier_id) VALUES (?,?)",
                    (mat_row[0], sup_row[0])
                )

if __name__ == '__main__':
    import_all()
    