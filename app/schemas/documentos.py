"""Colección: documentos

Campos (documento E1, secciones 3.2, 4.2 y A.13):
- titulo, tipo (guia/ficha_tecnica/pregunta_frecuente), idioma, fecha
- contenido_texto, fuente (opcional)
- metadatos {categoria, marca [], autor, etiquetas []}
  marca es un arreglo de nombres normalizados; [] = documento general sin marca.
- imagenes [ObjectId]
"""

NOMBRE = "documentos"

# RN-08
REGLAS = {
    "bsonType": "object",
    "required": [
        "titulo",
        "tipo",
        "idioma",
        "fecha",
        "contenido_texto",
        "metadatos",
    ],
    "properties": {
        "titulo": {"bsonType": "string", "minLength": 1},
        "tipo": {"enum": ["guia", "ficha_tecnica", "pregunta_frecuente"]},
        "idioma": {"enum": ["es", "en"]},
        "fecha": {"bsonType": "date"},
        "fuente": {"bsonType": "string"},
        "contenido_texto": {"bsonType": "string", "minLength": 1},
        "metadatos": {
            "bsonType": "object",
            "required": ["categoria", "marca"],
            "properties": {
                "categoria": {"bsonType": "string", "minLength": 1},
                "marca": {
                    "bsonType": "array",
                    "items": {"bsonType": "string"},
                },
                "autor": {"bsonType": "string"},
                "etiquetas": {
                    "bsonType": "array",
                    "items": {"bsonType": "string"},
                },
            },
        },
        "imagenes": {
            "bsonType": "array",
            "items": {"bsonType": "objectId"},
        },
    },
}

INDICES = [
    {
        "nombre": "idx_fecha_idioma",
        "campos": [("fecha", 1), ("idioma", 1)],
    },
    {
        # Búsqueda de texto completo sobre guías y fichas, con más peso al título.
        "nombre": "idx_texto",
        "campos": [("titulo", "text"), ("contenido_texto", "text")],
        "pesos": {"titulo": 3, "contenido_texto": 1},
        "idioma_por_defecto": "spanish",
    },
]
