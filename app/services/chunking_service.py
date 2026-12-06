"""
Servicio de chunking para el sistema RAG de repuestos.

Estrategias:
- Fixed-size
- Sentence-aware
- Semantic
"""

import numpy as np
from nltk.tokenize import sent_tokenize


def contar_tokens(texto, tokenizer):
    return len(tokenizer.encode(texto, add_special_tokens=True, truncation=False))


# ==========================================
# 1. FIXED-SIZE CHUNKING
# ==========================================


def fixed_size_chunking(texto, tokenizer, chunk_size=256, overlap=32):
    if not texto.strip():
        return []

    limite = chunk_size - tokenizer.num_special_tokens_to_add(pair=False)

    if not 0 <= overlap < limite:
        raise ValueError("Solapamiento inválido")

    offsets = tokenizer(
        texto,
        add_special_tokens=False,
        return_offsets_mapping=True,
        truncation=False,
        verbose=False,
    )["offset_mapping"]

    chunks = []
    inicio = 0

    while inicio < len(offsets):
        fin = min(inicio + limite, len(offsets))

        fragmento = texto[offsets[inicio][0] : offsets[fin - 1][1]].strip()

        while contar_tokens(fragmento, tokenizer) > chunk_size and fin > inicio + 1:
            fin -= 1

            fragmento = texto[offsets[inicio][0] : offsets[fin - 1][1]].strip()

        if contar_tokens(fragmento, tokenizer) > chunk_size:
            raise ValueError("Fragmento superior al límite")

        if fragmento:
            chunks.append(fragmento)

        if fin == len(offsets):
            break

        inicio = max(inicio + 1, fin - overlap)

    return chunks


# ==========================================
# FUNCION AUXILIAR: SEPARAR ORACIONES
# ==========================================


def separar_oraciones(texto, tokenizer, idioma="es", chunk_size=256):
    lenguaje = {"es": "spanish", "en": "english"}[idioma]

    oraciones = sent_tokenize(texto, language=lenguaje)

    segmentos = []

    for oracion in oraciones:
        if contar_tokens(oracion, tokenizer) > chunk_size:
            segmentos.extend(
                fixed_size_chunking(
                    oracion, tokenizer, chunk_size=chunk_size, overlap=0
                )
            )
        else:
            segmentos.append(oracion)

    return segmentos


# ==========================================
# 2. SENTENCE-AWARE CHUNKING
# ==========================================


def sentence_aware_chunking(
    texto, tokenizer, idioma="es", max_oraciones=5, chunk_size=256
):
    if not texto.strip():
        return []

    oraciones = separar_oraciones(texto, tokenizer, idioma, chunk_size)

    chunks = []
    actual = []

    for oracion in oraciones:

        candidato = " ".join(actual + [oracion])

        if actual and (
            len(actual) >= max_oraciones
            or contar_tokens(candidato, tokenizer) > chunk_size
        ):
            chunks.append(" ".join(actual))

            anterior = actual[-1]

            if (
                max_oraciones > 1
                and contar_tokens(anterior + " " + oracion, tokenizer) <= chunk_size
            ):
                actual = [anterior]
            else:
                actual = []

        actual.append(oracion)

    if actual:
        chunks.append(" ".join(actual))

    return chunks


# ==========================================
# 3. SEMANTIC CHUNKING
# ==========================================


def semantic_chunking(texto, modelo, idioma="es", umbral=0.80, chunk_size=256):
    if not texto.strip():
        return []

    tokenizer = modelo.tokenizer

    chunk_size = min(chunk_size, modelo.max_seq_length)

    oraciones = separar_oraciones(texto, tokenizer, idioma, chunk_size)

    if not oraciones:
        return []

    embeddings = modelo.encode(
        oraciones,
        normalize_embeddings=True,
        convert_to_numpy=True,
        show_progress_bar=False,
    )

    chunks = []
    actual = [oraciones[0]]

    for i in range(1, len(oraciones)):

        similitud = float(np.dot(embeddings[i - 1], embeddings[i]))

        candidato = " ".join(actual + [oraciones[i]])

        supera_limite = contar_tokens(candidato, tokenizer) > chunk_size

        cambio_tema = similitud < umbral and len(actual) >= 2

        if supera_limite or cambio_tema:
            chunks.append(" ".join(actual))
            actual = [oraciones[i]]
        else:
            actual.append(oraciones[i])

    if actual:
        chunks.append(" ".join(actual))

    return chunks


# ==========================================
# SELECCION DE ESTRATEGIA
# ==========================================


def generar_chunks(texto, estrategia, modelo, idioma="es"):
    tokenizer = modelo.tokenizer

    limite = min(256, modelo.max_seq_length)

    if estrategia == "fixed-size":
        return fixed_size_chunking(texto, tokenizer, chunk_size=limite)

    elif estrategia == "sentence-aware":
        return sentence_aware_chunking(texto, tokenizer, idioma, chunk_size=limite)

    elif estrategia == "semantic":
        return semantic_chunking(texto, modelo, idioma, chunk_size=limite)

    else:
        raise ValueError(f"Estrategia desconocida: {estrategia}")
