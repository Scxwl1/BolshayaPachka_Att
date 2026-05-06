from dataclasses import dataclass

@dataclass
class Material:
    id: int = 0
    name: str = ""
    material_type_id: int = 0
    material_type_name: str = ""
    quantity: float = 0.0
    min_quantity: float = 0.0
    unit: str = ""
    package_quantity: float = 1.0
    price: float = 0.0
    description: str = ""
    image: str = ""
    