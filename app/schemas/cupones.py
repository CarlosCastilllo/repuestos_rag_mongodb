"""Colección: cupones

Campos esperados (validados con $jsonSchema en init_db):
- codigo, descuento_pct, vigencia {desde, hasta}, usos_restantes (entero)
"""

NOMBRE = "cupones"

# RN-05
REGLAS = {
    "bsonType": "object",
    "required": ["codigo", "descuento_pct", "vigencia", "usos_restantes"],
    "properties": {
        "codigo": {
            "bsonType": "string",
            "minLength": 4,
            "maxLength": 20,
            "pattern": r"^[A-Z0-9_-]{4,20}$",
        },
        "descuento_pct": {
            "bsonType": "number",
            "minimum": 1,
            "maximum": 100,
        },
        "vigencia": {
            "bsonType": "object",
            "required": ["desde", "hasta"],
            "properties": {
                "desde": {"bsonType": "date"},
                "hasta": {"bsonType": "date"},
            },
        },
        "usos_restantes": {"bsonType": ["int", "long"], "minimum": 0},
    },
}

INDICES = [
    {
        "nombre": "uniq_codigo",
        "campos": [("codigo", 1)],
        "unico": True,
    },
]
