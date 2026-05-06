import math

PRODUCT_COEFFICIENTS = {
    1: 1.1,
    2: 2.5,
    3: 8.43
}

MATERIAL_REJECT_RATES = {
    1: 0.003,
    2: 0.0012
}

def get_quantity_for_product(product_type: int, material_type: int, count: int, width: float, length: float) -> int:
    if product_type not in PRODUCT_COEFFICIENTS or material_type not in MATERIAL_REJECT_RATES:
        return -1
    if count <= 0 or width <= 0 or length <= 0:
        return -1
    area = width * length
    quality_raw = count * area * PRODUCT_COEFFICIENTS[product_type]
    total = quality_raw * (1 + MATERIAL_REJECT_RATES[material_type])
    return math.ceil(total)
    