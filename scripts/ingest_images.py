
"""
Ingesta de embeddings de imagen.
Entrega 2 - Sistema RAG con MongoDB.

Modelo CLIP: 512 dimensiones.
"""

import argparse
import math
from pathlib import Path

from pymongo import UpdateOne

from app.services.db_service import get_db
from app.services.image_service import (
    generar_embedding_imagen,
    MODELO_CLIP
)


RAIZ = Path(__file__).resolve().parent.parent


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--aplicar", action="store_true"
    )

    args = parser.parse_args()

    db = get_db()

    imagenes = list(db.imagenes.find({}))

    operaciones = []
    errores = []
    existentes = 0

    print("Imagenes registradas:", len(imagenes))

    for numero, imagen in enumerate(imagenes, 1):

        nombre = imagen["nombre"]
        ruta = RAIZ / imagen["ruta_archivo"]

        print(f"[{numero}/{len(imagenes)}] {nombre}")

        if not ruta.is_file():
            errores.append(nombre)
            print("  Archivo no encontrado")
            continue

        try:
            anterior = imagen.get("embedding")

            if anterior:
                if (
                    len(anterior) == 512
                    and imagen.get("modelo") in (
                        MODELO_CLIP,
                        "clip-vit-base-patch32"
                    )
                ):
                    existentes += 1
                    print("  Ya vectorizada")
                    continue

                raise ValueError(
                    "Embedding existente incompatible"
                )

            vector = generar_embedding_imagen(ruta)

            if len(vector) != 512:
                raise ValueError(
                    "Dimensiones incorrectas"
                )

            if not all(math.isfinite(v) for v in vector):
                raise ValueError("Vector no valido")

            operaciones.append(
                UpdateOne(
                    {
                        "_id": imagen["_id"],
                        "$or": [
                            {"embedding": None},
                            {"embedding": []}
                        ]
                    },
                    {
                        "$set": {
                            "embedding": vector,
                            "modelo": MODELO_CLIP
                        }
                    }
                )
            )

            print("  Embedding generado: 512 dimensiones")

        except Exception as error:
            errores.append(nombre)
            print(f"  Error: {error}")

    print("\n===== RESUMEN DE IMAGENES =====")
    print("Total registradas:", len(imagenes))
    print("Embeddings generados:", len(operaciones))
    print("Ya vectorizadas:", existentes)
    print("Errores:", len(errores))

    if errores:
        print("\nArchivos pendientes:")

        for nombre in errores:
            print("-", nombre)

    if not args.aplicar:
        print("\nVISTA PREVIA: no se modifico MongoDB.")
        return

    if errores:
        print("Carga cancelada: revisar errores.")
        return

    if operaciones:
        resultado = db.imagenes.bulk_write(operaciones)

        print(
            "Imagenes actualizadas:",
            resultado.modified_count
        )

    print("Imagenes con 512 dimensiones:",
          db.imagenes.count_documents({
              "embedding": {"$size": 512}
          }))

    print("Ingesta finalizada.")


if __name__ == "__main__":
    main()
