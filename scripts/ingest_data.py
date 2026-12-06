"""Carga el dataset de data/seed en MongoDB y descarga las imágenes.

Orden de carga: categorias → marcas → motos → proveedores → productos
→ documentos → imagenes. Al final completa las referencias inversas
(productos.imagenes_ids, productos.documentos_ids y documentos.imagenes).

Los JSON se relacionan con claves de texto (por ejemplo "aceite_motul_5100");
este script las convierte en ObjectId.

Se puede ejecutar varias veces:
- Cada documento se busca por su clave y se actualiza con $set, así que no se
  duplica, conserva su _id y no pierde campos agregados después (embeddings).
- Las imágenes ya descargadas en data/imagenes no se vuelven a descargar.

Uso: python -m scripts.ingest_data
"""

import json
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from pymongo.errors import PyMongoError, WriteError

RAIZ = Path(__file__).resolve().parent.parent
CARPETA_SEED = RAIZ / "data" / "seed"
CARPETA_IMAGENES = RAIZ / "data" / "imagenes"

# Wikimedia rechaza (403) las descargas que no envían un User-Agent.
USER_AGENT = "rag-mongodb-ingesta/1.0 (proyecto academico)"

COLECCIONES_REQUERIDAS = [
    "categorias",
    "marcas",
    "motos",
    "proveedores",
    "productos",
    "documentos",
    "imagenes",
]


class Contador:
    """Lleva la cuenta de lo que pasó con cada colección."""

    def __init__(self) -> None:
        self.nuevos = 0
        self.actualizados = 0
        self.rechazados = 0

    def texto(self) -> str:
        return (
            f"{self.nuevos} nuevos, {self.actualizados} actualizados, "
            f"{self.rechazados} rechazados"
        )


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------


def leer_json(nombre_archivo: str) -> list[dict]:
    """Lee un archivo JSON de data/seed."""
    with open(CARPETA_SEED / nombre_archivo, encoding="utf-8") as archivo:
        return json.load(archivo)


def leer_documentos() -> list[dict]:
    """Une todos los archivos documentos_*.json en una sola lista."""
    documentos = []
    for ruta in sorted(CARPETA_SEED.glob("documentos_*.json")):
        documentos.extend(leer_json(ruta.name))
    return documentos


def a_fecha(texto: str) -> datetime:
    """Convierte "YYYY-MM-DD" en fecha (tipo date de MongoDB)."""
    return datetime.strptime(texto, "%Y-%m-%d").replace(tzinfo=timezone.utc)


def guardar(coleccion, filtro: dict, datos: dict, contador: Contador):
    """Inserta o actualiza un documento y devuelve su _id (None si falla)."""
    try:
        resultado = coleccion.update_one(filtro, {"$set": datos}, upsert=True)
    except WriteError as error:
        contador.rechazados += 1
        detalle = error.details.get("errmsg", "") if error.details else ""
        print(f"  ✘ {coleccion.name} {filtro}: rechazado por la validación. {detalle}")
        return None

    if resultado.upserted_id is not None:
        contador.nuevos += 1
        return resultado.upserted_id

    contador.actualizados += 1
    return coleccion.find_one(filtro, {"_id": 1})["_id"]


def referencia(mapa: dict, clave: str, que_es: str, origen: str):
    """Busca el _id de una clave; avisa si no existe."""
    if clave not in mapa:
        print(f"  ⚠ {origen}: {que_es} '{clave}' no existe, se omite la referencia.")
        return None
    return mapa[clave]


# ---------------------------------------------------------------------------
# Carga de cada colección
# ---------------------------------------------------------------------------


def cargar_categorias(db) -> dict:
    """Devuelve {nombre: _id}."""
    contador = Contador()
    ids = {}
    for categoria in leer_json("categorias.json"):
        nuevo_id = guardar(
            db["categorias"], {"nombre": categoria["nombre"]}, categoria, contador
        )
        if nuevo_id:
            ids[categoria["nombre"]] = nuevo_id
    print(f"✔ categorias: {contador.texto()}")
    return ids


def cargar_marcas(db) -> dict:
    """Devuelve {nombre: _id}."""
    contador = Contador()
    ids = {}
    for marca in leer_json("marcas.json"):
        nuevo_id = guardar(db["marcas"], {"nombre": marca["nombre"]}, marca, contador)
        if nuevo_id:
            ids[marca["nombre"]] = nuevo_id
    print(f"✔ marcas: {contador.texto()}")
    return ids


def cargar_motos(db) -> dict:
    """Devuelve {clave: moto completa con _id} para copiarla en productos."""
    contador = Contador()
    motos = {}
    for moto in leer_json("motos.json"):
        nuevo_id = guardar(db["motos"], {"clave": moto["clave"]}, moto, contador)
        if nuevo_id:
            motos[moto["clave"]] = {**moto, "_id": nuevo_id}
    print(f"✔ motos: {contador.texto()}")
    return motos


def cargar_proveedores(db) -> None:
    contador = Contador()
    for proveedor in leer_json("proveedores.json"):
        guardar(db["proveedores"], {"nombre": proveedor["nombre"]}, proveedor, contador)
    print(f"✔ proveedores: {contador.texto()}")


def cargar_productos(db, categorias: dict, marcas: dict, motos: dict) -> dict:
    """Devuelve {clave: _id}."""
    contador = Contador()
    ids = {}
    for producto in leer_json("productos.json"):
        clave = producto["clave"]
        origen = f"producto {clave}"

        categoria_id = referencia(
            categorias, producto["categoria_clave"], "categoría", origen
        )
        marca_id = referencia(marcas, producto["marca_clave"], "marca", origen)
        if categoria_id is None or marca_id is None:
            contador.rechazados += 1
            continue

        # Patrón de extensión: se copian los datos de la moto que más se consultan.
        compatibilidad = []
        for clave_moto in producto.get("compatibilidad", []):
            moto = motos.get(clave_moto)
            if moto is None:
                print(f"  ⚠ {origen}: moto '{clave_moto}' no existe, se omite.")
                continue
            compatibilidad.append(
                {
                    "moto_id": moto["_id"],
                    "marca": moto["marca"],
                    "modelo": moto["modelo"],
                    "cilindraje": moto["cilindraje"],
                }
            )

        datos = {
            "clave": clave,
            "nombre": producto["nombre"],
            "categoria": {"_id": categoria_id, "nombre": producto["categoria_clave"]},
            "marca": {"_id": marca_id, "nombre": producto["marca_clave"]},
            "precio": producto["precio"],
            "stock": producto["stock"],
            "especificaciones": producto["especificaciones"],
            "compatibilidad": compatibilidad,
            "descripcion": producto.get("descripcion", ""),
        }
        nuevo_id = guardar(db["productos"], {"clave": clave}, datos, contador)
        if nuevo_id:
            ids[clave] = nuevo_id
    print(f"✔ productos: {contador.texto()}")
    return ids


def cargar_documentos(db, productos: dict) -> tuple[dict, dict]:
    """Devuelve ({clave: _id}, {clave_producto: [ids de documentos]})."""
    contador = Contador()
    ids = {}
    documentos_por_producto: dict = {}

    for documento in leer_documentos():
        clave = documento["clave"]
        datos = {
            "clave": clave,
            "titulo": documento["titulo"],
            "tipo": documento["tipo"],
            "idioma": documento["idioma"],
            "fecha": a_fecha(documento["fecha"]),
            "contenido_texto": documento["contenido_texto"],
            "metadatos": documento["metadatos"],
        }
        if "fuente" in documento:
            datos["fuente"] = documento["fuente"]

        nuevo_id = guardar(db["documentos"], {"clave": clave}, datos, contador)
        if nuevo_id is None:
            continue
        ids[clave] = nuevo_id

        # La relación producto-documento se guarda en productos.documentos_ids.
        for clave_producto in documento.get("productos_relacionados", []):
            if referencia(productos, clave_producto, "producto", f"documento {clave}"):
                documentos_por_producto.setdefault(clave_producto, []).append(nuevo_id)

    print(f"✔ documentos: {contador.texto()}")
    return ids, documentos_por_producto


def descargar_imagen(url: str, destino: Path) -> bool:
    """Descarga una imagen si todavía no existe. Devuelve True si quedó en disco."""
    if destino.exists() and destino.stat().st_size > 0:
        return True

    solicitud = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    for intento in range(3):
        try:
            with urllib.request.urlopen(solicitud, timeout=30) as respuesta:
                tipo = respuesta.headers.get("Content-Type", "")
                if not tipo.startswith("image/"):
                    print(f"  ✘ {destino.name}: la URL no devolvió una imagen ({tipo}).")
                    return False
                destino.write_bytes(respuesta.read())
            time.sleep(0.5)  # Pausa corta para no saturar a Wikimedia.
            return True
        except Exception as error:
            espera = 2 * (intento + 1)
            print(
                f"  ⚠ {destino.name}: falló la descarga ({type(error).__name__}), "
                f"reintento en {espera} s."
            )
            time.sleep(espera)
    print(f"  ✘ {destino.name}: no se pudo descargar.")
    return False


def cargar_imagenes(db, productos: dict, documentos: dict) -> tuple[dict, dict, int]:
    """Descarga y registra las imágenes.

    Devuelve ({clave_producto: [ids]}, {clave_documento: [ids]}, descargas fallidas).
    """
    CARPETA_IMAGENES.mkdir(parents=True, exist_ok=True)
    contador = Contador()
    imagenes_por_producto: dict = {}
    imagenes_por_documento: dict = {}
    fallidas = 0

    for imagen in leer_json("imagenes.json"):
        clave = imagen["clave"]
        origen = f"imagen {clave}"

        # RN-12: cada imagen pertenece a un producto o a un documento, no a ambos.
        if "producto_clave" in imagen:
            padre = ("producto_id", productos, imagen["producto_clave"], "producto")
        else:
            padre = ("doc_id", documentos, imagen["documento_clave"], "documento")
        campo_padre, mapa_padre, clave_padre, que_es = padre
        padre_id = referencia(mapa_padre, clave_padre, que_es, origen)
        if padre_id is None:
            contador.rechazados += 1
            continue

        destino = CARPETA_IMAGENES / imagen["nombre"]
        if not descargar_imagen(imagen["url"], destino):
            fallidas += 1
            continue

        datos = {
            "clave": clave,
            campo_padre: padre_id,
            "nombre": imagen["nombre"],
            # Ruta relativa a la carpeta rag-mongodb, igual en todos los equipos.
            "ruta_archivo": destino.relative_to(RAIZ).as_posix(),
            "url": imagen["url"],
            "formato": imagen["formato"],
            "tamano_kb": round(destino.stat().st_size / 1024, 1),
            "fecha": a_fecha(imagen["fecha"]),
            "descripcion": imagen.get("descripcion", ""),
            "etiquetas": imagen.get("etiquetas", []),
        }
        for opcional in ("pagina_fuente", "licencia", "autor"):
            if opcional in imagen:
                datos[opcional] = imagen[opcional]

        nuevo_id = guardar(db["imagenes"], {"clave": clave}, datos, contador)
        if nuevo_id is None:
            continue
        if campo_padre == "producto_id":
            imagenes_por_producto.setdefault(clave_padre, []).append(nuevo_id)
        else:
            imagenes_por_documento.setdefault(clave_padre, []).append(nuevo_id)

    print(f"✔ imagenes: {contador.texto()}, {fallidas} descargas fallidas")
    return imagenes_por_producto, imagenes_por_documento, fallidas


def completar_referencias(
    db,
    productos: dict,
    documentos: dict,
    documentos_por_producto: dict,
    imagenes_por_producto: dict,
    imagenes_por_documento: dict,
) -> None:
    """Llena los arreglos de ObjectId que apuntan a imágenes y documentos."""
    for clave, producto_id in productos.items():
        db["productos"].update_one(
            {"_id": producto_id},
            {
                "$set": {
                    "imagenes_ids": imagenes_por_producto.get(clave, []),
                    "documentos_ids": documentos_por_producto.get(clave, []),
                }
            },
        )
    for clave, documento_id in documentos.items():
        db["documentos"].update_one(
            {"_id": documento_id},
            {"$set": {"imagenes": imagenes_por_documento.get(clave, [])}},
        )
    print("✔ referencias completadas (productos ↔ imágenes y documentos)")


# ---------------------------------------------------------------------------
# Programa principal
# ---------------------------------------------------------------------------


def main() -> int:
    try:
        from app.services.db_service import get_db

        db = get_db()
        existentes = set(db.list_collection_names())
    except Exception as error:
        print(
            f"No se pudo acceder a la base de datos ({type(error).__name__}). "
            "Revisa el archivo .env y la conexión con MongoDB Atlas."
        )
        return 1

    faltantes = [nombre for nombre in COLECCIONES_REQUERIDAS if nombre not in existentes]
    if faltantes:
        print(
            "Faltan colecciones: " + ", ".join(faltantes) + ". "
            "Ejecuta primero: python -m scripts.init_db"
        )
        return 1

    print(f"Cargando el dataset de {CARPETA_SEED.relative_to(RAIZ).as_posix()}\n")
    try:
        categorias = cargar_categorias(db)
        marcas = cargar_marcas(db)
        motos = cargar_motos(db)
        cargar_proveedores(db)
        productos = cargar_productos(db, categorias, marcas, motos)
        documentos, documentos_por_producto = cargar_documentos(db, productos)
        imagenes_por_producto, imagenes_por_documento, fallidas = cargar_imagenes(
            db, productos, documentos
        )
        completar_referencias(
            db,
            productos,
            documentos,
            documentos_por_producto,
            imagenes_por_producto,
            imagenes_por_documento,
        )
    except PyMongoError as error:
        print(f"\n✘ Error de MongoDB durante la carga ({type(error).__name__}): {error}")
        return 1

    print("\nTotales en la base:")
    for nombre in COLECCIONES_REQUERIDAS:
        print(f"  {nombre}: {db[nombre].count_documents({})}")

    if fallidas:
        print(
            f"\n⚠ {fallidas} imágenes no se descargaron. "
            "Vuelve a ejecutar el script para reintentarlas."
        )
        return 1
    print("\n✔ Ingesta terminada")
    return 0


if __name__ == "__main__":
    sys.exit(main())
