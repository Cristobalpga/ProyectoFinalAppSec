from decimal import Decimal, InvalidOperation
import re
from werkzeug.exceptions import BadRequest

def text_field(value, label, maximum, required=True):
    value = (value or '').strip()
    if required and not value:
        raise ValueError(f'{label}: campo obligatorio.')
    if len(value) > maximum or any(ord(ch) < 32 for ch in value):
        raise ValueError(f'{label}: valor no válido.')
    return value

def positive_int(value, label='Cantidad', allow_zero=False):
    try:
        number = int(value)
    except (TypeError, ValueError):
        raise ValueError(f'{label}: debe ser un número entero.')
    if number < (0 if allow_zero else 1) or number > 1_000_000:
        raise ValueError(f'{label}: fuera de rango.')
    return number

def money(value, label='Precio'):
    try:
        number = Decimal(str(value)).quantize(Decimal('0.01'))
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError(f'{label}: importe no válido.')
    if not number.is_finite() or number < 0 or number > Decimal('9999999999.99'):
        raise ValueError(f'{label}: fuera de rango.')
    return number

def sku_value(value):
    value = text_field(value, 'SKU', 40)
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]{0,39}', value):
        raise ValueError('SKU: formato no válido.')
    return value.upper()
