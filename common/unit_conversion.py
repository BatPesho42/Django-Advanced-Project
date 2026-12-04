from decimal import Decimal


unit_conversions = {
    'g': ('mass', Decimal('1')),
    'kg': ('mass', Decimal('1000')),
    'ml': ('volume', Decimal('1')),
    'l': ('volume', Decimal('1000')),
    'pcs': ('count', Decimal('1')),
}

base_units = {
    'mass': 'g',
    'volume': 'ml',
    'count': 'pcs',
}

def convert_unit(value: Decimal, from_unit: str, to_unit: str) -> Decimal:
    if from_unit not in unit_conversions or to_unit not in unit_conversions:
        raise ValueError("Invalid unit")

    if from_unit == to_unit:
        return value

    from_base, from_scale = unit_conversions[from_unit]
    to_base, to_scale = unit_conversions[to_unit]

    if from_base != to_base:
        raise ValueError(f"Cannot convert {from_unit} to {to_unit}")

    return value * from_scale / to_scale