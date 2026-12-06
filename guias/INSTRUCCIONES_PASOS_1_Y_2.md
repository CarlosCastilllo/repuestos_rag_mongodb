# Instrucciones paso a paso: reglas, índices normales e índices vectoriales

> **Cómo usar este archivo:** ponlo en la raíz del proyecto, junto a `INSTRUCCIONES_REGLAS_E_INDICES.md`, ábrelo con tu asistente de IA y escribe:
> *"Lee INSTRUCCIONES_PASOS_1_Y_2.md y guíame paso a paso, un micro-paso a la vez."*

---

## 0. Forma de trabajar (obligatoria)

1. Haz **un solo micro-paso por mensaje**.
2. Al terminarlo, dime en 2 o 3 líneas qué hiciste y qué comando debo ejecutar (si hay uno).
3. **Espera mi "ok"** antes de pasar al siguiente. No avances por tu cuenta.
4. Explica en lenguaje sencillo; evita tecnicismos innecesarios.
5. Antes de modificar un archivo que no esté mencionado aquí, pregúntame.
6. Nunca imprimas ni escribas credenciales ni la cadena de conexión.
7. No insertes datos en las colecciones del proyecto, ni crees API, RAG, embeddings o chunking.

## 1. Contexto

- Proyecto Python con MongoDB Atlas (clúster gratuito M0), ya conectado.
- `python -m scripts.init_db` ya crea las 15 colecciones vacías.
- Cada colección tiene su archivo en `app/schemas/` con las variables `REGLAS` e `INDICES` (y `INDICE_VECTORIAL` en `chunks.py` e `imagenes.py`).
- Esta tarea cubre dos pasos:
  - **Paso 1:** reglas de validación e índices normales.
  - **Paso 2:** índices vectoriales de Atlas.

---

## PASO 1: reglas de validación e índices normales

La especificación completa (reglas por colección, formato de los índices y tabla de índices) está en **`INSTRUCCIONES_REGLAS_E_INDICES.md`**. Léelo completo antes de empezar y úsalo como única fuente de verdad para este paso.

Micro-pasos:

- **1.0** Revisa el estado actual de los 15 archivos de `app/schemas/`: dime cuáles ya tienen `REGLAS` e `INDICES` llenos y cuáles no. No cambies nada todavía. Si todo el paso 1 ya está hecho, dímelo y salta al **1.7**.
- **1.1** Ajusta `scripts/init_db.py` para soportar índices únicos, parciales y de texto con pesos (sección 6 del otro archivo). Si ya lo hace, dímelo.
- **1.2** Grupo A, catálogo: `categorias`, `marcas`, `motos`, `productos`. Luego yo ejecuto `python -m scripts.init_db`.
- **1.3** Grupo B, personas: `clientes`, `proveedores`. Luego yo ejecuto `init_db`.
- **1.4** Grupo C, venta: `pedidos`, `pagos`, `cupones`. Luego yo ejecuto `init_db`.
- **1.5** Grupo D, inventario y opiniones: `movimientos_inventario`, `resenas`. Luego yo ejecuto `init_db`.
- **1.6** Grupo E, capa RAG: `documentos`, `chunks`, `imagenes`, `consultas`. Luego yo ejecuto `init_db`.
- **1.7** Crea el script `scripts/verify_db.py`, que para cada una de las 15 colecciones imprima:
  - si tiene reglas de validación (sí/no),
  - los nombres de sus índices normales,
  - la cantidad de documentos.

  Al final debe mostrar un resumen (cuántas colecciones tienen reglas y cuántos índices hay en total). Yo lo ejecuto con `python -m scripts.verify_db` y guardo la salida como evidencia.

**Checkpoint del paso 1:** `init_db` corre dos veces seguidas sin errores, y `verify_db` muestra las 15 colecciones con reglas y con los índices de la tabla.

---

## PASO 2: índices vectoriales de Atlas

Un índice vectorial es lo que permite buscar por significado (similitud entre vectores). Se crea en Atlas con una instrucción distinta a la de los índices normales.

### Especificación

| Colección | Nombre del índice | Campo del vector | Dimensiones | Similitud | Campos de filtro |
|---|---|---|---|---|---|
| `chunks` | `vector_chunks` | `embedding` | 384 | `cosine` | `estrategia_chunking`, `idioma`, `categoria` |
| `imagenes` | `vector_imagenes` | `embedding` | 512 | `cosine` | `producto_id` |

Definición para `chunks` (la de `imagenes` es igual, cambiando dimensiones y filtros):

```json
{
  "fields": [
    { "type": "vector", "path": "embedding", "numDimensions": 384, "similarity": "cosine" },
    { "type": "filter", "path": "estrategia_chunking" },
    { "type": "filter", "path": "idioma" },
    { "type": "filter", "path": "categoria" }
  ]
}
```

Los campos `filter` son los únicos por los que se podrá filtrar dentro de la búsqueda vectorial.

### Micro-pasos

- **2.1** Revisa que `requirements.txt` tenga `pymongo>=4.7` y que la versión instalada soporte `create_search_index`. Dime la versión instalada.
- **2.2** En `app/schemas/chunks.py` e `imagenes.py`, llena `INDICE_VECTORIAL` con un diccionario del estilo `{"nombre": ..., "definicion": {...}}` usando la especificación de arriba.
- **2.3** Ajusta `scripts/init_db.py` para que, **después** de crear colecciones e índices normales, procese `INDICE_VECTORIAL` de las colecciones que lo tengan:
  - Consulta los índices de búsqueda existentes con `list_search_indexes`.
  - Si no existe uno con ese nombre, créalo con `create_search_index`, usando `SearchIndexModel` de `pymongo.operations` con `type="vectorSearch"`. Imprime `✔ chunks: índice vectorial vector_chunks solicitado (puede tardar un minuto en estar listo)`.
  - Si ya existe con ese nombre, imprime `• chunks: índice vectorial ya existía` y no hagas nada más.
  - Si existe con el mismo nombre pero distinta definición, avísame con un mensaje claro y **no lo borres ni lo reemplaces**.
  - Si la creación falla (por ejemplo, por permisos o porque no es Atlas), captura el error, muéstralo en español, imprime la definición en JSON para que yo la pueda pegar en la interfaz de Atlas (*Atlas Search → Create Search Index → Vector Search*) y continúa.
  - Recuerda que Atlas M0 permite máximo 3 índices de búsqueda; aquí se crean 2.
- **2.4** Yo ejecuto `python -m scripts.init_db` y te cuento el resultado.
- **2.5** Amplía `scripts/verify_db.py` para que también muestre, por cada índice vectorial: nombre, colección, estado (`status`) y si es consultable (`queryable`). Yo lo ejecuto hasta que ambos aparezcan listos (`READY`).
- **2.6** Ejecuta mentalmente la prueba de idempotencia y dime qué esperas ver: al correr `init_db` por segunda vez no debe crear nada nuevo ni fallar.

**Checkpoint del paso 2:**
- `init_db` crea los 2 índices vectoriales y una segunda ejecución dice que ya existían.
- En Atlas (pestaña *Atlas Search*) aparecen `vector_chunks` y `vector_imagenes` como activos.
- `verify_db` los muestra con estado listo.

---

## 2. Evidencias que debo guardar

Dime en qué momento exacto debo hacer cada captura o guardar cada salida:

1. Salida de `init_db` (primera ejecución completa).
2. Salida de `verify_db` con reglas e índices normales.
3. Captura de Atlas con las colecciones y sus índices.
4. Captura de Atlas con los 2 índices vectoriales activos.

## 3. Al finalizar

Dame un resumen corto, en lenguaje sencillo, de lo que quedó configurado y de cualquier decisión que hayas tomado por tu cuenta.
