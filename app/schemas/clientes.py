"""Colección: clientes

Campos esperados (validados con $jsonSchema en init_db):
- nombre, telefono, correo (opcional), tipo, direcciones [{alias, calle, ciudad, principal}]
"""

NOMBRE = "clientes"

REGLAS = {
    "bsonType": "object",
    "required": ["nombre", "telefono"],
    "properties": {
        "nombre": {"bsonType": "string"},
        "telefono": {"bsonType": "string"},
        "correo": {
            "bsonType": "string",
            "pattern": r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
        },
        "tipo": {
            "bsonType": "string",
            "enum": ["particular", "mototaxista", "domiciliario", "taller"],
        },
        "direcciones": {
            "bsonType": "array",
            "maxItems": 5,
            "items": {
                "bsonType": "object",
                "required": ["alias", "calle", "ciudad"],
                "properties": {
                    "alias": {"bsonType": "string"},
                    "calle": {"bsonType": "string"},
                    "ciudad": {"bsonType": "string"},
                    "principal": {"bsonType": "bool"},
                },
            },
        },
    },
}

INDICES = [
    {
        "nombre": "uniq_telefono",
        "campos": [("telefono", 1)],
        "unico": True,
    },
    {
        "nombre": "uniq_correo_parcial",
        "campos": [("correo", 1)],
        "unico": True,
        "parcial": {"correo": {"$type": "string"}},
    },
]
