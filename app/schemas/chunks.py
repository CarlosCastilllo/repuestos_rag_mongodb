"""Colección: chunks

Campos (documento E1, secciones 3.2, 4.2 y A.13):
- doc_id, chunk_index, estrategia_chunking, chunk_texto, embedding [384]
- modelo, fecha_ingesta
- Metadatos copiados del documento padre para la búsqueda híbrida:
  idioma, categoria, tipo, marca [], fecha
- num_tokens (opcional): tokens del tokenizer del modelo, sin tokens especiales
"""

NOMBRE = "chunks"

ESTRATEGIAS = ["fixed-size", "sentence-aware", "semantic"]
TIPOS_DOCUMENTO = ["guia", "ficha_tecnica", "pregunta_frecuente"]
MODELO_EMBEDDINGS = "all-MiniLM-L6-v2"

# RN-09, RN-10
REGLAS = {
    "bsonType": "object",
    "required": [
        "doc_id",
        "chunk_index",
        "estrategia_chunking",
        "chunk_texto",
        "embedding",
        "modelo",
        "fecha_ingesta",
        "idioma",
        "categoria",
        "tipo",
        "marca",
        "fecha",
    ],
    "properties": {
        "doc_id": {"bsonType": "objectId"},
        "chunk_index": {"bsonType": ["int", "long"], "minimum": 0},
        "estrategia_chunking": {"enum": ESTRATEGIAS},
        "chunk_texto": {"bsonType": "string", "minLength": 1},
        "embedding": {
            "bsonType": "array",
            "minItems": 384,
            "maxItems": 384,
            "items": {"bsonType": "number"},
        },
        "modelo": {"enum": [MODELO_EMBEDDINGS]},
        "idioma": {"enum": ["es", "en"]},
        "categoria": {"bsonType": "string", "minLength": 1},
        "tipo": {"enum": TIPOS_DOCUMENTO},
        "marca": {"bsonType": "array", "items": {"bsonType": "string"}},
        "fecha": {"bsonType": "date"},
        "fecha_ingesta": {"bsonType": "date"},
        "num_tokens": {"bsonType": ["int", "long"], "minimum": 1},
    },
}

INDICES = [
    {
        # Reconstruir un documento en orden y evitar chunks repetidos (RN-09).
        "nombre": "uniq_doc_estrategia_indice",
        "campos": [
            ("doc_id", 1),
            ("estrategia_chunking", 1),
            ("chunk_index", 1),
        ],
        "unico": True,
    },
    {
        # Comparar estrategias de chunking y filtrar por idioma y categoría.
        "nombre": "idx_estrategia_idioma_categoria",
        "campos": [
            ("estrategia_chunking", 1),
            ("idioma", 1),
            ("categoria", 1),
        ],
    },
]

INDICE_VECTORIAL = {
    "nombre": "vector_index",
    "definicion": {
        "fields": [
            {
                "type": "vector",
                "path": "embedding",
                "numDimensions": 384,
                "similarity": "cosine",
            },
            {"type": "filter", "path": "estrategia_chunking"},
            {"type": "filter", "path": "idioma"},
            {"type": "filter", "path": "categoria"},
            {"type": "filter", "path": "fecha"},
            {"type": "filter", "path": "tipo"},
            {"type": "filter", "path": "marca"},
        ]
    },
}
