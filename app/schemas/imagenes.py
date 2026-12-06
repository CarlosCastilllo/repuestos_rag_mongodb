"""Colección: imagenes

Campos (documento E1, secciones 3.2, 4.2 y A.13):
- producto_id o doc_id (exactamente uno de los dos, RN-12)
- nombre, ruta_archivo, formato, tamano_kb, fecha
- descripcion, etiquetas []
- embedding [512] y modelo (opcionales hasta que la imagen se procese con CLIP)

El embedding se calcula sobre los píxeles de la imagen, no sobre ruta_archivo.
"""

NOMBRE = "imagenes"

# RN-12
REGLAS = {
    "bsonType": "object",
    "required": ["nombre", "ruta_archivo", "formato", "tamano_kb", "fecha"],
    # Exactamente un padre: un producto o un documento, nunca ambos ni ninguno.
    "oneOf": [
        {"required": ["producto_id"], "not": {"required": ["doc_id"]}},
        {"required": ["doc_id"], "not": {"required": ["producto_id"]}},
    ],
    "properties": {
        "producto_id": {"bsonType": "objectId"},
        "doc_id": {"bsonType": "objectId"},
        "nombre": {"bsonType": "string", "minLength": 1},
        "ruta_archivo": {"bsonType": "string", "minLength": 1},
        "formato": {"enum": ["jpg", "jpeg", "png", "webp"]},
        "tamano_kb": {"bsonType": "number", "exclusiveMinimum": True, "minimum": 0},
        "fecha": {"bsonType": "date"},
        "descripcion": {"bsonType": "string"},
        "etiquetas": {
            "bsonType": "array",
            "items": {"bsonType": "string"},
        },
        "embedding": {
            "bsonType": "array",
            "minItems": 512,
            "maxItems": 512,
            "items": {"bsonType": "number"},
        },
        "modelo": {"bsonType": "string"},
    },
}

INDICES = [
    {
        # Imágenes de un producto.
        "nombre": "idx_producto",
        "campos": [("producto_id", 1)],
    },
    {
        # Imágenes de un documento.
        "nombre": "idx_documento",
        "campos": [("doc_id", 1)],
    },
]

INDICE_VECTORIAL = {
    "nombre": "vector_index_img",
    "definicion": {
        "fields": [
            {
                "type": "vector",
                "path": "embedding",
                "numDimensions": 512,
                "similarity": "cosine",
            },
            {"type": "filter", "path": "producto_id"},
        ]
    },
}
