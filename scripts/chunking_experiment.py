
"""
Generación e ingesta de chunks para la Entrega 2.

Por defecto ejecuta una vista previa.
Utilizar --aplicar para guardar en MongoDB.
"""

import argparse
import math
from datetime import datetime, timezone

from pymongo import UpdateOne

from app.services.db_service import get_db
from app.services.chunking_service import generar_chunks
from app.services.embedding_service import (
    obtener_modelo,
    generar_embeddings,
    MODELO_EMBEDDING
)


ESTRATEGIAS = [
    "fixed-size",
    "sentence-aware",
    "semantic"
]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--aplicar", action="store_true"
    )
    args = parser.parse_args()

    db = get_db()

    if args.aplicar and db.chunks.count_documents({}) > 0:
        raise RuntimeError(
            "Ya existen chunks. Revisar antes de cargar."
        )

    documentos = list(
        db.documentos.find({}).sort("_id", 1)
    )

    if not documentos:
        raise RuntimeError("No hay documentos para procesar")

    modelo = obtener_modelo()

    registros = []

    estadisticas = {
        estrategia: {"cantidad": 0, "tokens": 0}
        for estrategia in ESTRATEGIAS
    }

    print("Documentos encontrados:", len(documentos))
    print("Procesando documentos...\n")

    for numero, doc in enumerate(documentos, start=1):

        texto = doc["contenido_texto"]
        metadatos = doc["metadatos"]

        for estrategia in ESTRATEGIAS:

            chunks = generar_chunks(
                texto,
                estrategia,
                modelo,
                doc["idioma"]
            )

            vectores = generar_embeddings(chunks)

            if not chunks or len(chunks) != len(vectores):
                raise ValueError(
                    f"Error procesando {doc['_id']}"
                )

            for indice, (chunk, vector) in enumerate(
                zip(chunks, vectores)
            ):

                num_tokens = len(
                    modelo.tokenizer.encode(
                        chunk,
                        add_special_tokens=False,
                        truncation=False
                    )
                )

                tokens_totales = len(
                    modelo.tokenizer.encode(
                        chunk,
                        add_special_tokens=True,
                        truncation=False
                    )
                )

                if tokens_totales > modelo.max_seq_length:
                    raise ValueError("Chunk demasiado largo")

                if len(vector) != 384 or not all(
                    math.isfinite(v) for v in vector
                ):
                    raise ValueError("Embedding incorrecto")

                registro = {
                    "doc_id": doc["_id"],
                    "chunk_index": indice,
                    "estrategia_chunking": estrategia,
                    "chunk_texto": chunk,
                    "embedding": vector,
                    "modelo": MODELO_EMBEDDING,
                    "idioma": doc["idioma"],
                    "categoria": metadatos["categoria"],
                    "tipo": doc["tipo"],
                    "marca": metadatos["marca"],
                    "fecha": doc["fecha"],
                    "fecha_ingesta": datetime.now(timezone.utc),
                    "num_tokens": num_tokens
                }

                registros.append(registro)

                estadisticas[estrategia]["cantidad"] += 1
                estadisticas[estrategia]["tokens"] += num_tokens

        print(
            f"[{numero}/{len(documentos)}] "
            f"{doc['titulo']}"
        )

    print("\n===== RESUMEN DE CHUNKING =====")

    for estrategia, datos in estadisticas.items():

        promedio = (
            datos["tokens"] / datos["cantidad"]
            if datos["cantidad"] else 0
        )

        print(f"\nEstrategia: {estrategia}")
        print("Cantidad:", datos["cantidad"])
        print(f"Promedio de tokens: {promedio:.2f}")

    print("\nTotal de chunks:", len(registros))

    if not args.aplicar:
        print("VISTA PREVIA: no se modificó MongoDB.")
        return

    operaciones = [
        UpdateOne(
            {
                "doc_id": r["doc_id"],
                "estrategia_chunking": r["estrategia_chunking"],
                "chunk_index": r["chunk_index"]
            },
            {"$setOnInsert": r},
            upsert=True
        )
        for r in registros
    ]

    resultado = db.chunks.bulk_write(
        operaciones, ordered=True
    )

    print("Chunks insertados:", resultado.upserted_count)
    print("Ingesta finalizada.")


if __name__ == "__main__":
    main()

