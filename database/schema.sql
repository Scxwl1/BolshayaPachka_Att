CREATE TABLE IF NOT EXISTS MaterialType (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS Material (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    material_type_id INTEGER NOT NULL,
    quantity REAL NOT NULL DEFAULT 0,
    min_quantity REAL NOT NULL DEFAULT 0,
    unit TEXT NOT NULL,
    package_quantity REAL NOT NULL DEFAULT 1,
    price REAL NOT NULL DEFAULT 0,
    description TEXT,
    image TEXT,
    FOREIGN KEY (material_type_id) REFERENCES MaterialType(id) ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS Supplier (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    type TEXT,
    inn TEXT UNIQUE,
    rating INTEGER,
    start_date TEXT
);

CREATE TABLE IF NOT EXISTS MaterialSupplier (
    material_id INTEGER NOT NULL,
    supplier_id INTEGER NOT NULL,
    PRIMARY KEY (material_id, supplier_id),
    FOREIGN KEY (material_id) REFERENCES Material(id) ON DELETE CASCADE,
    FOREIGN KEY (supplier_id) REFERENCES Supplier(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS MaterialQuantityHistory (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    material_id INTEGER NOT NULL,
    change_type TEXT,
    quantity_change REAL NOT NULL DEFAULT 0,
    change_date TEXT,
    employee_id INTEGER,
    FOREIGN KEY (material_id) REFERENCES Material(id) ON DELETE CASCADE
);

-- зглушка
CREATE TABLE IF NOT EXISTS Product (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    article TEXT,
    product_type_id INTEGER
);

CREATE TABLE IF NOT EXISTS ProductMaterial (
    product_id INTEGER NOT NULL,
    material_id INTEGER NOT NULL,
    PRIMARY KEY (product_id, material_id),
    FOREIGN KEY (product_id) REFERENCES Product(id) ON DELETE CASCADE,
    FOREIGN KEY (material_id) REFERENCES Material(id) ON DELETE RESTRICT
);
