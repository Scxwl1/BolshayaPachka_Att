import sqlite3
import os

class DBManager:
    def __init__(self, db_path: str = "database/materials.db"):
        self.db_path = db_path
        self.conn = None

    def connect(self):
        self.conn = sqlite3.connect(self.db_path)
        self.conn.execute("PRAGMA foreign_keys = ON")
        return self.conn

    def execute_script(self, script: str):
        with self.conn:
            self.conn.executescript(script)

    def execute_query(self, query: str, params=()):
        cursor = self.conn.cursor()
        cursor.execute(query, params)
        return cursor

    def execute_update(self, query: str, params=()):
        with self.conn:
            self.conn.execute(query, params)

    def execute_insert(self, query: str, params=()):
        with self.conn:
            cursor = self.conn.execute(query, params)
            return cursor.lastrowid

    def close(self):
        if self.conn:
            self.conn.close()

    def create_schema(self):
        schema_path = os.path.join(os.path.dirname(__file__), '..', 'database', 'schema.sql')
        with open(schema_path, 'r', encoding='utf-8') as f:
            script = f.read()
        self.execute_script(script)

    def get_materials_page(self, page: int, per_page: int, sort_field: str, sort_dir: str,
                           filter_type_id: int = None, search: str = ""):
        offset = (page - 1) * per_page
        base = """FROM Material m JOIN MaterialType mt ON m.material_type_id = mt.id"""
        params = []
        conditions = []
        if filter_type_id is not None:
            conditions.append("m.material_type_id = ?")
            params.append(filter_type_id)
        if search:
            conditions.append("(m.name LIKE ? OR m.description LIKE ?)")
            like = f"%{search}%"
            params.extend([like, like])
        where = ""
        if conditions:
            where = " WHERE " + " AND ".join(conditions)
        order = f" ORDER BY {sort_field} {sort_dir}"
        query = f"SELECT m.id, m.name, m.material_type_id, mt.name, m.quantity, m.min_quantity, m.unit, m.package_quantity, m.price, m.description, m.image {base}{where}{order} LIMIT ? OFFSET ?"
        params.extend([per_page, offset])
        cursor = self.execute_query(query, params)
        rows = cursor.fetchall()
        count_query = f"SELECT COUNT(*) {base}{where}"
        count_cursor = self.execute_query(count_query, params[:-2])
        total = count_cursor.fetchone()[0]
        return rows, total

    def get_material_by_id(self, material_id: int):
        cur = self.execute_query("""SELECT m.id, m.name, m.material_type_id, mt.name, m.quantity,
                                    m.min_quantity, m.unit, m.package_quantity, m.price, m.description, m.image
                                    FROM Material m JOIN MaterialType mt ON m.material_type_id = mt.id
                                    WHERE m.id = ?""", (material_id,))
        return cur.fetchone()

    def get_suppliers_for_material(self, material_id: int):
        cur = self.execute_query("""SELECT s.id, s.name FROM Supplier s
                                    JOIN MaterialSupplier ms ON s.id = ms.supplier_id
                                    WHERE ms.material_id = ?""", (material_id,))
        return cur.fetchall()

    def get_all_suppliers(self):
        cur = self.execute_query("SELECT id, name FROM Supplier ORDER BY name")
        return cur.fetchall()

    def add_supplier_to_material(self, material_id: int, supplier_id: int):
        self.execute_update("INSERT OR IGNORE INTO MaterialSupplier (material_id, supplier_id) VALUES (?,?)",
                            (material_id, supplier_id))

    def remove_supplier_from_material(self, material_id: int, supplier_id: int):
        self.execute_update("DELETE FROM MaterialSupplier WHERE material_id=? AND supplier_id=?",
                            (material_id, supplier_id))

    def get_material_types(self):
        cur = self.execute_query("SELECT id, name FROM MaterialType ORDER BY name")
        return cur.fetchall()

    def update_material(self, material_id: int, data: dict):
        query = """UPDATE Material SET name=?, material_type_id=?, quantity=?, min_quantity=?, unit=?,
                   package_quantity=?, price=?, description=?, image=? WHERE id=?"""
        self.execute_update(query, (data['name'], data['material_type_id'], data['quantity'],
                                    data['min_quantity'], data['unit'], data['package_quantity'],
                                    data['price'], data['description'], data['image'], material_id))

    def insert_material(self, data: dict):
        query = """INSERT INTO Material (name, material_type_id, quantity, min_quantity, unit,
                   package_quantity, price, description, image) VALUES (?,?,?,?,?,?,?,?,?)"""
        return self.execute_insert(query, (data['name'], data['material_type_id'], data['quantity'],
                                           data['min_quantity'], data['unit'], data['package_quantity'],
                                           data['price'], data['description'], data['image']))

    def delete_material(self, material_id: int):
        used = self.execute_query("SELECT COUNT(*) FROM ProductMaterial WHERE material_id=?", (material_id,))
        if used.fetchone()[0] > 0:
            return False
        self.execute_update("DELETE FROM Material WHERE id=?", (material_id,))
        return True

    def update_materials_min_quantity(self, ids: list, new_min: float):
        self.execute_update(f"UPDATE Material SET min_quantity=? WHERE id IN ({','.join('?'*len(ids))})",
                            [new_min] + ids)
                            