# Instrucciones para el asistente de código: esqueleto del proyecto RAG con MongoDB

> **Cómo usar este archivo:** ábrelo en VS Code junto a tu asistente de IA (Copilot, Claude Code, etc.) y escribe:
> *"Lee INSTRUCCIONES_PROYECTO.md y ejecútalo paso a paso."*

---

## 1. Contexto

Proyecto universitario: sistema RAG con MongoDB (Atlas, clúster gratuito M0) para una tienda de repuestos de motos. Esta tarea es **solo la base del proyecto** (Entrega 1: configuración del entorno). Las demás partes se agregan después, de a poco.

## 2. Objetivo de esta tarea (alcance estricto)

Generar:

1. La **estructura de carpetas y archivos** del proyecto.
2. La **conexión a MongoDB** leyendo las credenciales desde un `.env`.
3. Un script que **verifique la conexión** y muestre el resultado por consola.
4. Un script que **cree las 15 colecciones vacías** (con un lugar preparado para sus reglas e índices, que se llenarán después).
5. **Scripts vacíos** (solo comentarios) para saber dónde irá cada cosa más adelante.

## 3. Lo que NO debes hacer

- No crear API, endpoints, FastAPI, Flask ni front.
- No implementar RAG, embeddings, chunking, ingesta de datos ni llamadas a ningún LLM.
- No insertar datos de ejemplo en las colecciones del proyecto.
- No poner credenciales en el código. No imprimir nunca la cadena de conexión completa ni la contraseña.
- No complicar el código: debe ser simple, legible y fácil de explicar por un estudiante.

## 4. Stack y convenciones

- Python 3.10 o superior.
- Librerías: `pymongo` (versión 4.7 o superior) y `python-dotenv`.
- Comentarios, docstrings y mensajes de consola **en español**.
- Funciones pequeñas, nombres claros. Sin clases innecesarias.
- Cada carpeta de código lleva su `__init__.py`.

## 5. Estructura de carpetas a crear

```
rag-mongodb/
├── .env.example
├── .gitignore
├── requirements.txt
├── README.md
├── app/
│   ├── __init__.py
│   ├── services/
│   │   ├── __init__.py
│   │   └── db_service.py
│   ├── schemas/
│   │   ├── __init__.py          ← lista COLECCIONES con las 15 colecciones
│   │   └── (un archivo por colección, ver sección 7)
│   └── utils/
│       ├── __init__.py
│       └── env.py
├── scripts/
│   ├── __init__.py
│   ├── test_connection.py
│   ├── init_db.py
│   ├── ingest_data.py           ← vacío por ahora (solo comentarios)
│   ├── chunking_experiment.py   ← vacío por ahora (solo comentarios)
│   └── test_queries.py          ← vacío por ahora (solo comentarios)
└── data/
    └── test_queries.json        ← contiene solo una lista vacía: []
```

## 6. Archivos de configuración

**`.env.example`** (el `.env` real lo crea cada integrante copiando este):
```
MONGODB_URI=mongodb+srv://USUARIO:CLAVE@CLUSTER.mongodb.net/?retryWrites=true&w=majority
MONGODB_DB_NAME=repuestos_rag
```

**`.gitignore`:** debe ignorar como mínimo `.env`, `__pycache__/`, `*.pyc`, `venv/`, `.venv/`, `.vscode/`.

**`requirements.txt`:** `pymongo>=4.7` y `python-dotenv`.

**`README.md`:** instrucciones breves en español para:
1. Crear el entorno virtual e instalar dependencias.
2. Copiar `.env.example` a `.env` y completar los datos.
3. Ejecutar `python -m scripts.test_connection`.
4. Ejecutar `python -m scripts.init_db`.

## 7. Código a generar

### `app/utils/env.py`
- Carga el `.env` con `python-dotenv`.
- Expone `MONGODB_URI` y `MONGODB_DB_NAME`.
- Si falta alguna variable, lanza un error claro en español que diga cuál falta.

### `app/services/db_service.py`
- `get_client()`: devuelve un `MongoClient` reutilizable (se crea una sola vez), con `serverSelectionTimeoutMS=5000`.
- `get_db()`: devuelve la base de datos configurada en `MONGODB_DB_NAME`.
- `ping()`: ejecuta `ping` contra el servidor y devuelve `True` o `False`.
- Esta es **la única parte del proyecto que se conecta a Mongo**. Todo lo demás (scripts, y más adelante la API) debe pedirle la conexión a este archivo.

### `app/schemas/` (un archivo por colección)

Colecciones (nombres exactos, sin tildes ni ñ): `productos`, `categorias`, `marcas`, `motos`, `clientes`, `proveedores`, `pedidos`, `pagos`, `cupones`, `resenas`, `movimientos_inventario`, `documentos`, `chunks`, `imagenes`, `consultas`.

Cada archivo debe tener exactamente esta forma (con `NOMBRE` propio):

```python
"""Colección: categorias

Campos esperados (referencia, aún sin validar):
- nombre, descripcion
"""

NOMBRE = "categorias"

# TODO: reglas de validación ($jsonSchema). None = sin reglas por ahora.
REGLAS = None

# TODO: índices normales. Formato de cada índice:
# {"campos": [("nombre", 1)], "unico": True, "nombre": "uniq_nombre"}
INDICES = []
```

Los archivos `chunks.py` e `imagenes.py` llevan además, vacío y comentado:
```python
# TODO: índice vectorial de Atlas (se crea después, no en esta tarea)
INDICE_VECTORIAL = None
```

Pon como comentario, en el docstring de cada archivo, los **campos de referencia** de su colección:

| Colección | Campos de referencia |
|---|---|
| categorias | nombre, descripcion |
| marcas | nombre, pais |
| motos | marca, modelo, cilindraje, anio_desde, anio_hasta |
| proveedores | nombre, contacto, telefono |
| productos | nombre, categoria {_id, nombre}, marca {_id, nombre}, precio, stock, especificaciones {}, compatibilidad [{moto_id, marca, modelo, cilindraje}], rating_promedio, total_resenas, imagenes_ids [], documentos_ids [] |
| imagenes | producto_id, documento_id, url, formato, tamano, fecha, embedding [512] |
| movimientos_inventario | producto_id, tipo (entrada/salida/ajuste), cantidad, proveedor_id, pedido_id, fecha |
| cupones | codigo, descuento_pct, vigente_hasta, usos_restantes |
| pedidos | cliente_id, vendedor, canal (mostrador/whatsapp), fecha, items [{producto_id, nombre_snapshot, precio_pagado, cantidad}], cupon_aplicado {codigo, descuento_pct}, envio {tipo, estado, guia}, devoluciones [], total |
| pagos | pedido_id, metodo, valor, estado, fecha |
| clientes | nombre, telefono, email, tipo, direcciones [{alias, calle, ciudad, principal}] |
| resenas | producto_id, cliente_id, rating, texto, fecha |
| documentos | titulo, tipo (guia/ficha/faq), idioma, fecha, contenido_texto, producto_ids [] |
| chunks | doc_id, chunk_index, estrategia_chunking, chunk_texto, embedding [384], modelo, idioma, categoria, fecha_ingesta |
| consultas | pregunta, estrategias_chunking, chunks_recuperados [{chunk_id, score}], respuesta, tiempos, fecha |

(La clave primaria de cada colección es el `_id` de Mongo; los `cod_...` del diagrama son solo etiquetas.)

`app/schemas/__init__.py` debe importar los 15 módulos y exponer una lista `COLECCIONES` con ellos, para que `init_db.py` la recorra.

### `scripts/test_connection.py`
Debe, en este orden, mostrando cada paso por consola:
1. Hacer `ping` al clúster.
2. Insertar un documento en una colección temporal llamada `_test_connection`.
3. Leerlo.
4. Borrarlo y eliminar la colección temporal.
5. Imprimir `✔ Conexión verificada correctamente` y el nombre de la base de datos (nunca la URI).

Si algo falla, capturar el error y mostrar un mensaje claro en español con la causa probable: URI mal escrita, usuario o clave incorrectos, o IP no autorizada en *Network Access* de Atlas. Terminar con código de salida distinto de 0.

### `scripts/init_db.py`
Debe poder **ejecutarse varias veces sin fallar** (idempotente). Para cada colección de `COLECCIONES`:
1. Si no existe, crearla. Si `REGLAS` no es `None`, crearla con `validator={"$jsonSchema": ...}`, `validationLevel="strict"` y `validationAction="error"`.
2. Si ya existe y `REGLAS` no es `None`, actualizar sus reglas con el comando `collMod`.
3. Crear los índices de `INDICES` (si la lista está vacía, no crear ninguno).
4. Imprimir una línea por colección, por ejemplo:
   `✔ categorias: creada (0 índices)` o `• categorias: ya existía (0 índices)`.

Al final, imprimir un resumen: cuántas colecciones se crearon, cuántas ya existían y cuántas fallaron. Si alguna falla, continuar con las demás y terminar con código de salida distinto de 0.

### Scripts vacíos (`ingest_data.py`, `chunking_experiment.py`, `test_queries.py`)
Solo un docstring y comentarios `# TODO` que expliquen qué irá ahí:
- `ingest_data.py`: cargar documentos e imágenes desde JSON/CSV hacia las colecciones.
- `chunking_experiment.py`: generar los chunks con las tres estrategias (fixed-size, sentence-aware, semantic) y guardarlos con el campo `estrategia_chunking`.
- `test_queries.py`: ejecutar las 10 consultas de `data/test_queries.json` sobre cada estrategia y mostrar resultados.

## 8. Criterios de aceptación

Al terminar debe cumplirse todo esto:

- [ ] `pip install -r requirements.txt` funciona.
- [ ] Con un `.env` válido, `python -m scripts.test_connection` imprime `✔ Conexión verificada correctamente`.
- [ ] `python -m scripts.init_db` crea las 15 colecciones vacías, y una segunda ejecución no da errores.
- [ ] Ningún archivo contiene credenciales y el `.gitignore` excluye el `.env`.
- [ ] Los scripts vacíos existen, con comentarios que indican qué irá en cada uno.

## 9. Al finalizar

1. No ejecutes nada que use credenciales reales.
2. Dame un resumen corto de qué hace cada archivo creado, en lenguaje sencillo.
3. Indícame los comandos exactos para correr los dos scripts, en orden.
