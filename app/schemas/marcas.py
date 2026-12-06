"""Colección: marcas

Campos esperados (validados con $jsonSchema en init_db):
- nombre, pais
"""

NOMBRE = "marcas"

REGLAS = {
    "bsonType": "object",
    "required": ["nombre"],
    "properties": {
        "nombre": {"bsonType": "string"},
    },
}

INDICES = [
    {
        "nombre": "uniq_nombre",
        "campos": [("nombre", 1)],
        "unico": True,
    },
]
