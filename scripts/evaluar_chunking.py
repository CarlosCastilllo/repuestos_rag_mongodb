import json
import inspect

from pathlib import Path
from datetime import datetime
from bson import ObjectId

from app.services.db_service import get_db
from app.services.rag_service import generar_respuesta_rag, consultar_llm, MODELO_LLM

ESTRATEGIAS = ["fixed-size", "sentence-aware", "semantic"]

TOP_K = 5

RAIZ = Path(__file__).resolve().parents[1]

ARCHIVO_CONSULTAS = RAIZ / "data" / "test_queries.json"

CARPETA_RESULTADOS = RAIZ / "resultados"

FUENTES_ESPERADAS = {
    1: ["Guía completa de mantenimiento del sistema de frenos de la moto"],
    2: ["Guía de cambio de aceite para motos de 125 cc"],
    3: ["Aceite mineral, semisintético y sintético: diferencias y cuál elegir"],
    4: [
        "Guía de cambio de aceite para motos de 125 cc",
        "Aceite mineral, semisintético y sintético: diferencias y cuál elegir",
        "Guía de aceites para motos en clima cálido en Colombia",
        "Mantenimiento básico de la moto: aceite, frenos y cadena en una sola revisión",
        "Cambio de aceite y filtro paso a paso para motos con filtro de cartucho",
        "Cómo guardar la moto varias semanas: aceite, batería, combustible y llantas",
    ],
    5: ["Cómo cambiar la banda de freno trasera de una moto paso a paso"],
    6: ["Torques de apriete para los tornillos del motor de la moto"],
    7: [
        "¿Qué aceite le sirve a mi moto de 125 cc si la uso todos los días en la ciudad?",
        "Qué banda de freno necesita una moto de 125 cc de uso diario en ciudad",
    ],
    8: [
        "¿Por qué mi moto frena mal y chilla?",
        "Síntomas de fallas en los frenos de la moto y sus causas",
    ],
    9: [
        "Recommended oil viscosity for 4-stroke motorcycles in hot climates",
        "Technical sheet: Castrol Power1 4T motorcycle oils",
    ],
    10: [],
}


def adaptar_filtros(consulta):

    filtros = dict(consulta.get("filtros", {}))

    fecha_desde = filtros.pop("fecha_desde", None)
    filtros.pop("fecha_hasta_excluida", None)

    if fecha_desde:
        filtros["anio"] = int(fecha_desde[:4])

    return filtros


def guardar_resultados(archivo, datos):

    archivo.write_text(
        json.dumps(datos, ensure_ascii=False, indent=2, default=str), encoding="utf-8"
    )


def ejecutar_experimento():

    db = get_db()

    consultas = json.loads(ARCHIVO_CONSULTAS.read_text(encoding="utf-8"))

    CARPETA_RESULTADOS.mkdir(exist_ok=True)

    fecha = datetime.now().strftime("%Y%m%d_%H%M%S")

    archivo = CARPETA_RESULTADOS / f"experimento_chunking_{fecha}.json"

    datos = {
        "fecha": fecha,
        "modelo_llm": MODELO_LLM,
        "modelo_embedding": "all-MiniLM-L6-v2",
        "top_k": TOP_K,
        "numCandidates": 100,
        "configuracion_llm": inspect.getsource(consultar_llm),
        "resultados": [],
    }

    total = len(consultas) * len(ESTRATEGIAS)
    contador = 0

    for consulta in consultas:

        for estrategia in ESTRATEGIAS:

            contador += 1

            print(
                f"\n[{contador}/{total}] " f"Consulta {consulta['id']} - {estrategia}",
                flush=True,
            )

            filtros = adaptar_filtros(consulta)

            registro = {
                "id_consulta": consulta["id"],
                "pregunta": consulta["consulta"],
                "estrategia": estrategia,
                "filtros": filtros,
                "respuesta_esperada": (
                    consulta.get("respuesta_esperada") or consulta["que_esperamos"]
                ),
                "fuentes_esperadas": FUENTES_ESPERADAS[consulta["id"]],
                "relevancia": None,
                "exactitud": None,
                "cobertura": None,
            }

            try:

                resultado = generar_respuesta_rag(
                    pregunta=consulta["consulta"],
                    estrategia=estrategia,
                    top_k=TOP_K,
                    guardar=True,
                    **filtros,
                )

                historial = db.consultas.find_one(
                    {"_id": ObjectId(resultado["consulta_id"])}
                )

                registro.update(
                    {
                        "estado": "correcto",
                        "consulta_id": resultado["consulta_id"],
                        "respuesta": resultado["respuesta"],
                        "fuentes": resultado["fuentes"],
                        "contexto": resultado["contexto_recuperado"],
                        "chunks_recuperados": historial["chunks_recuperados"],
                        "tiempos": resultado["tiempos"],
                    }
                )

                print("Respuesta registrada.")
                print("Tiempo total:", resultado["tiempos"]["total_ms"], "ms")

            except Exception as error:

                registro["estado"] = "error"
                registro["error"] = str(error)

                print("ERROR:", error)

            datos["resultados"].append(registro)

            guardar_resultados(archivo, datos)

    exitosas = sum(r["estado"] == "correcto" for r in datos["resultados"])

    print("\n===== EXPERIMENTO FINALIZADO =====")
    print("Ejecuciones:", contador)
    print("Exitosas:", exitosas)
    print("Errores:", contador - exitosas)
    print("Archivo:", archivo)


if __name__ == "__main__":
    ejecutar_experimento()
