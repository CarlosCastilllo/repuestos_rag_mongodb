"""
Servicio de busqueda semantica e hibrida.
Entrega 2 - Sistema RAG con MongoDB.
"""

from datetime import datetime, timezone

from app.services.db_service import get_db
from app.services.embedding_service import generar_embedding

ESTRATEGIAS = ["fixed-size", "sentence-aware", "semantic"]


def buscar_texto(
    pregunta,
    estrategia="fixed-size",
    top_k=5,
    idioma=None,
    categoria=None,
    marca=None,
    tipo=None,
    anio=None,
):

    if not pregunta.strip():
        raise ValueError("La pregunta no puede estar vacia")

    if estrategia not in ESTRATEGIAS:
        raise ValueError("Estrategia no valida")

    if not 1 <= top_k <= 20:
        raise ValueError("top_k debe estar entre 1 y 20")

    db = get_db()

    vector = generar_embedding(pregunta)

    # Filtros de busqueda hibrida

    filtros = {"estrategia_chunking": estrategia}

    if idioma:
        filtros["idioma"] = idioma

    if categoria:
        filtros["categoria"] = categoria

    if marca:
        filtros["marca"] = marca

    if tipo:
        filtros["tipo"] = tipo

    if anio is not None:

        if not 1 <= anio <= 9998:
            raise ValueError("Anio no valido")

        filtros["fecha"] = {
            "$gte": datetime(anio, 1, 1, tzinfo=timezone.utc),
            "$lt": datetime(anio + 1, 1, 1, tzinfo=timezone.utc),
        }

    pipeline = [
        {
            "$vectorSearch": {
                "index": "vector_index",
                "path": "embedding",
                "queryVector": vector,
                "numCandidates": max(100, top_k * 20),
                "limit": top_k,
                "filter": filtros,
            }
        },
        {
            "$project": {
                "_id": 1,
                "doc_id": 1,
                "chunk_index": 1,
                "chunk_texto": 1,
                "estrategia_chunking": 1,
                "idioma": 1,
                "categoria": 1,
                "marca": 1,
                "tipo": 1,
                "fecha": 1,
                "puntaje": {"$meta": "vectorSearchScore"},
            }
        },
        {
            "$lookup": {
                "from": "documentos",
                "localField": "doc_id",
                "foreignField": "_id",
                "as": "documento",
            }
        },
        {
            "$addFields": {
                "titulo": {"$arrayElemAt": ["$documento.titulo", 0]},
                "fuente": {"$arrayElemAt": ["$documento.fuente", 0]},
            }
        },
        {"$project": {"documento": 0}},
    ]

    resultados = list(db.chunks.aggregate(pipeline))

    return resultados


# ==========================================
# BUSQUEDA MULTIMODAL CON CLIP
# ==========================================

from app.services.image_service import (
    generar_embedding_imagen,
    generar_embedding_texto_clip,
)


def buscar_imagenes_vector(vector, top_k=5):

    if len(vector) != 512:
        raise ValueError("El vector debe tener 512 dimensiones")

    if not 1 <= top_k <= 20:
        raise ValueError("top_k debe estar entre 1 y 20")

    db = get_db()

    pipeline = [
        {
            "$vectorSearch": {
                "index": "vector_index_img",
                "path": "embedding",
                "queryVector": vector,
                "numCandidates": max(100, top_k * 20),
                "limit": top_k,
            }
        },
        {
            "$project": {
                "_id": 1,
                "producto_id": 1,
                "doc_id": 1,
                "nombre": 1,
                "ruta_archivo": 1,
                "descripcion": 1,
                "etiquetas": 1,
                "puntaje": {"$meta": "vectorSearchScore"},
            }
        },
        {
            "$lookup": {
                "from": "productos",
                "localField": "producto_id",
                "foreignField": "_id",
                "as": "producto",
            }
        },
        {
            "$addFields": {
                "nombre_producto": {"$arrayElemAt": ["$producto.nombre", 0]},
                "precio": {"$arrayElemAt": ["$producto.precio", 0]},
                "stock": {"$arrayElemAt": ["$producto.stock", 0]},
            }
        },
        {"$project": {"producto": 0}},
    ]

    return list(db.imagenes.aggregate(pipeline))


# ==========================================
# IMAGEN -> IMAGEN
# ==========================================


def buscar_por_imagen(imagen, top_k=5):

    vector = generar_embedding_imagen(imagen)

    return buscar_imagenes_vector(vector, top_k)


# ==========================================
# TEXTO -> IMAGEN
# ==========================================


def buscar_imagenes_por_texto(texto, top_k=5):

    vector = generar_embedding_texto_clip(texto)

    return buscar_imagenes_vector(vector, top_k)
