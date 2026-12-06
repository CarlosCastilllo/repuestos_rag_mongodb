"""
Servicio de embeddings de texto para el sistema RAG.
Modelo: all-MiniLM-L6-v2
Dimensiones: 384
"""

from functools import lru_cache
from sentence_transformers import SentenceTransformer

MODELO_EMBEDDING = "all-MiniLM-L6-v2"
DIMENSIONES = 384


@lru_cache(maxsize=1)
def obtener_modelo():
    modelo = SentenceTransformer(MODELO_EMBEDDING, device="cpu")

    if modelo.get_sentence_embedding_dimension() != DIMENSIONES:
        raise ValueError("Dimensiones incorrectas del modelo")

    return modelo


def generar_embeddings(textos):
    if not textos:
        return []

    modelo = obtener_modelo()

    vectores = modelo.encode(
        textos,
        batch_size=32,
        normalize_embeddings=True,
        convert_to_numpy=True,
        show_progress_bar=False,
    )

    return vectores.tolist()


def generar_embedding(texto):
    if not texto.strip():
        raise ValueError("El texto no puede estar vacío")

    return generar_embeddings([texto])[0]
