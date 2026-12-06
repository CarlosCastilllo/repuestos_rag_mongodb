# Sistema RAG NoSQL con MongoDB — Repuestos de motocicletas

Proyecto académico de Bases de Datos No Relacionales. Universidad de Caldas.

Sistema de recuperación y generación aumentada (RAG) sobre un catálogo de repuestos y una base de conocimiento de motocicletas. Integra MongoDB Atlas, búsqueda vectorial e híbrida, embeddings de texto e imágenes, tres estrategias de chunking y una API REST con generación local mediante Ollama.

> Prototipo académico: los contenidos del dataset y las respuestas generadas no constituyen instrucciones de reparación verificadas ni recomendaciones profesionales. Los datos comerciales de prueba son ficticios.

## 1. Arquitectura

```text
Documentos JSON ──> Chunking (3 estrategias) ──> MiniLM (384 dimensiones)
                                                     │
Imágenes ─────────> CLIP (512 dimensiones) ────────────┤
                                                     v
                                             MongoDB Atlas
                                                     │
Usuario ──> FastAPI ──> recuperación vectorial / filtros / agregaciones
                     ├──> /search y /search/image: resultados y metadatos
                     └──> /rag: contexto ──> Ollama ──> respuesta y fuentes
                                                └──> historial en consultas
```

- MongoDB Atlas: documentos BSON, validadores, índices convencionales y vectoriales (`vector_index`, `vector_index_img`).
- Texto: Sentence Transformers, `all-MiniLM-L6-v2`.
- Imágenes y texto-imagen: `openai/clip-vit-base-patch32`.
- API: Python, FastAPI y Uvicorn; documentación interactiva Swagger.
- LLM local: Ollama. El experimento registrado se realizó con `llama3.2:3b`.
- Agregaciones: `$match`, `$lookup`, `$project`, `$group`, entre otros operadores.

## 2. Requisitos

- Python 3.12 (entorno utilizado: 3.12.10), Git y acceso a MongoDB Atlas.
- Ollama instalado y ejecutándose localmente.
- Conexión a Internet para instalar dependencias, descargar modelos e imágenes y acceder a Atlas.
- PyTorch y Torchvision para CPU; no se requiere GPU.

Las versiones exactas del entorno utilizado están en `requirements.txt` (generado con `pip freeze`).

## 3. Instalación (Windows, Git Bash)

```bash
git clone https://github.com/CarlosCastilllo/repuestos_rag_mongodb.git
cd repuestos_rag_mongodb
python -m venv .venv
./.venv/Scripts/python.exe -m pip install --upgrade pip
```

Instalar primero las versiones de PyTorch para CPU registradas en el entorno y luego el resto de las dependencias:

```bash
./.venv/Scripts/python.exe -m pip install torch==2.15.0+cpu torchvision==0.29.2+cpu --index-url https://download.pytorch.org/whl/cpu
./.venv/Scripts/python.exe -m pip install -r requirements.txt
```

Si la instalación en otro equipo no encuentra una versión fijada, comprobar la compatibilidad de Python y la disponibilidad de las ruedas en los índices oficiales antes de modificar las versiones. La instalación limpia en un segundo equipo no fue verificada.

Descargar los recursos de NLTK utilizados en la segmentación por oraciones:

```bash
./.venv/Scripts/python.exe -m nltk.downloader punkt_tab
```

## 4. Configuración de MongoDB Atlas

Copiar el archivo de ejemplo y completar los valores en `.env`:

```bash
cp .env.example .env
```

```dotenv
MONGODB_URI=mongodb+srv://<usuario>:<contrasena>@<cluster>.mongodb.net/?retryWrites=true&w=majority
MONGODB_DB_NAME=repuestos_rag
```

Usar las credenciales propias autorizadas por el equipo, configurar la lista de acceso de red de Atlas y conceder únicamente los permisos necesarios. No publicar `.env`, copias de este archivo, credenciales ni cadenas de conexión reales.

Verificar conexión y estructura:

```bash
./.venv/Scripts/python.exe -m scripts.test_connection
./.venv/Scripts/python.exe -m scripts.verify_db
```

Los índices vectoriales deben aparecer disponibles para consultas (`queryable`). Su construcción puede tardar.

## 5. Inicialización e ingesta

**Si se utiliza el clúster compartido ya preparado, omitir la inicialización y todas las escrituras de esta sección.** Ejecutar los comandos de verificación de la sección anterior y pasar a la configuración de Ollama.

### Base nueva (vacía)

```bash
./.venv/Scripts/python.exe -m scripts.init_db
./.venv/Scripts/python.exe -m scripts.ingest_data
```

`ingest_data` utiliza `data/seed/`, carga los documentos y descarga las imágenes a `data/imagenes/`. La carpeta de imágenes descargadas no forma parte del repositorio original; se genera localmente. El script original identifica registros por `clave` para evitar duplicarlos.

Para preparar una base nueva con los datos comerciales ficticios, revisar primero la vista previa y aplicar solo después de comprobarla:

```bash
./.venv/Scripts/python.exe -m scripts.ingest_comercial
./.venv/Scripts/python.exe -m scripts.ingest_comercial --aplicar
```

### Embeddings y chunking

Revisar la vista previa antes de aplicar cada ingesta:

```bash
./.venv/Scripts/python.exe -m scripts.chunking_experiment
./.venv/Scripts/python.exe -m scripts.chunking_experiment --aplicar
./.venv/Scripts/python.exe -m scripts.ingest_images
./.venv/Scripts/python.exe -m scripts.ingest_images --aplicar
./.venv/Scripts/python.exe -m scripts.verify_db
```

Las tres estrategias se almacenan simultáneamente en `chunks`, diferenciadas por `estrategia_chunking`. Los embeddings de imágenes se almacenan en `imagenes`. Los modelos se descargan automáticamente en su primer uso.

| Estrategia | Parámetros implementados |
|---|---|
| `fixed-size` | 256 tokens incluyendo especiales, solapamiento de 32 |
| `sentence-aware` | Hasta 5 oraciones, solapamiento de 1, límite de tokens |
| `semantic` | Similitud coseno entre oraciones consecutivas, umbral 0,80 y límite de tokens |

### Migración de un esquema antiguo (solo si aplica)

`python -m scripts.migrate_pdf_schema` se reserva para una base previamente inicializada con el esquema anterior, sin datos en `documentos`, `chunks` e `imagenes`. No ejecutarlo sobre la base compartida ya poblada. Consultar también la [guía de instalación original](GUIA_INSTALACION.md).

## 6. Ollama

Instalar desde [ollama.com](https://ollama.com/) y descargar el modelo utilizado en el experimento:

```bash
ollama pull llama3.2:3b
ollama list
```

Si Git Bash no reconoce el comando por el PATH en Windows, usar la ruta de la instalación local (si coincide con la de tu equipo):

```bash
"$(cygpath -u "$LOCALAPPDATA")/Programs/Ollama/ollama.exe" pull llama3.2:3b
```

Ollama debe estar activo en `http://127.0.0.1:11434`. Si no está iniciado, abrir la aplicación o ejecutar `ollama serve` cuando no exista otra instancia activa. Verificar que `MODELO_LLM` en `app/services/rag_service.py` corresponda al modelo descargado. La configuración registrada en el experimento fue Llama 3.2 3B, temperatura 0,1, `num_ctx=4096`, `num_predict=320`; cualquier modificación posterior debe documentarse como una variante distinta.

## 7. Ejecutar la API

Con Atlas accesible y Ollama activo, ejecutar desde la raíz:

```bash
./.venv/Scripts/python.exe -m uvicorn app.main:app --reload
```

- Swagger: http://127.0.0.1:8000/docs
- OpenAPI: http://127.0.0.1:8000/openapi.json

| Método y ruta | Función |
|---|---|
| `GET /` | Información del servicio |
| `POST /search` | Búsqueda semántica, híbrida o texto-imagen |
| `POST /search/image` | Búsqueda por similitud de imágenes |
| `POST /rag` | Recuperación, generación local, fuentes e historial |

### Ejemplos de solicitudes (Swagger)

**Búsqueda semántica** — `POST /search`, `application/json`:

```json
{
  "query": "¿Qué documentos hablan sobre el mantenimiento del sistema de frenos?",
  "modo": "texto",
  "estrategia_chunking": "sentence-aware",
  "top_k": 5
}
```

**Búsqueda híbrida** — `POST /search`:

```json
{
  "query": "Guías en español sobre aceites publicadas en 2025",
  "modo": "texto",
  "estrategia_chunking": "semantic",
  "top_k": 5,
  "filtros": {"idioma": "es", "categoria": "lubricantes", "tipo": "guia", "anio": 2025}
}
```

Los filtros textuales admitidos son `idioma`, `categoria`, `marca`, `tipo` y `anio`. `top_k` admite de 1 a 20 (5 por defecto).

**Texto-imagen** — `POST /search`:

```json
{
  "query": "motorcycle brake pads",
  "modo": "texto_imagen",
  "top_k": 5
}
```

**Imagen-imagen** — `POST /search/image`, `multipart/form-data`: seleccionar una imagen en el campo `archivo` (por ejemplo `data/imagenes/bateria_03.jpg` si está descargada), y fijar `top_k=5`. Tamaño máximo del archivo: 10 MB. Se devuelve la lista de imágenes similares y sus datos asociados.

**RAG** — `POST /rag`:

```json
{
  "query": "¿Cuál es la diferencia entre aceite mineral, semisintético y sintético?",
  "estrategia_chunking": "semantic",
  "top_k": 5
}
```

El servicio recupera fragmentos, construye el contexto, invoca el LLM y valida las referencias numéricas; registra la pregunta, respuesta, fragmentos recuperados, puntajes y tiempos en `consultas`. Si no dispone de evidencia suficiente o las citas no superan la validación de formato, puede abstenerse. La validación numérica de citas no garantiza exactitud semántica.

## 8. Aggregation Framework

```bash
./.venv/Scripts/python.exe -m scripts.consultas_agregacion
```

Consulta de inventario y cobertura de imágenes con `$match`, `$lookup`, `$project` y `$group`; estadísticas de chunking con agrupación por estrategia, conteos, longitud media y extremos. Son consultas de lectura.

## 9. Experimento de chunking

Se evaluaron diez preguntas de `data/test_queries.json` sobre las tres estrategias (30 ejecuciones). `top_k=5`, `numCandidates=100` y el mismo modelo LLM para el experimento.

Para reproducirlo, solo si se necesita una nueva ejecución:

```bash
./.venv/Scripts/python.exe -m scripts.evaluar_chunking
```

Este comando registra nuevas consultas en MongoDB y genera un JSON fechado en `resultados/`. Ejecutarlo consume tiempo de generación y no es necesario para consultar los resultados ya guardados.

### Resultados registrados (6 de diciembre de 2026)

110 documentos, 63 imágenes, 2.968 chunks. Las 30 ejecuciones terminaron sin errores técnicos y recuperaron 150 fragmentos en total, contando cada recuperación por separado.

| Indicador | Fixed-size | Sentence-aware | Semantic |
|---|---:|---:|---:|
| Chunks | 480 | 834 | 1.654 |
| Tokens promedio | 229,16 | 141,96 | 59,34 |
| Similitud media de los recuperados | 0,8169 | 0,8283 | 0,8449 |
| Latencia RAG media | 81,31 s | 47,17 s | 32,73 s |
| Respuestas con fuentes (de 10) | 5 | 2 | 2 |
| Abstenciones (de 10) | 5 | 8 | 8 |

Semantic obtuvo mayor similitud media y menor latencia total en estas ejecuciones. Fixed-size produjo más respuestas con fuentes y obtuvo mayor valoración cualitativa propuesta de la respuesta final. La similitud no equivale a relevancia comprobada, y una cita no garantiza exactitud. Las calificaciones de calidad requieren validación del equipo.

- [Resultados originales](resultados/experimento_chunking_20261206_123057.json).
- [Evaluación cualitativa propuesta](resultados/evaluacion_chunking_20261206.json).
- [Cinco casos de demostración](resultados/demostraciones.md).
- [Capturas de Swagger](evidencias/).

## 10. Estructura del repositorio

```text
repuestos_rag_mongodb/
├── app/
│   ├── main.py
│   ├── services/
│   │   ├── db_service.py
│   │   ├── chunking_service.py
│   │   ├── embedding_service.py
│   │   ├── image_service.py
│   │   ├── search_service.py
│   │   └── rag_service.py
│   └── utils/
├── data/
│   ├── seed/
│   ├── imagenes/             # Generadas localmente
│   └── test_queries.json
├── scripts/                  # Inicialización, ingesta, consultas, evaluación
├── evidencias/               # Capturas de demostración
├── resultados/               # Experimento y valoración
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## 11. Limitaciones y recomendaciones

- El LLM local presenta latencias elevadas, repeticiones de texto, respuestas parciales y abstenciones pese a recuperar fuentes relacionadas. Las 30 ejecuciones sin errores técnicos no equivalen a 30 respuestas correctas.
- Los chunks de tamaño fijo pueden cortar palabras; los semánticos pueden perder contexto de documentos extensos. La recuperación de fragmentos vecinos y la selección de fuentes por título son mejoras por integrar y validar.
- El modelo de texto utilizado no está especializado en español; sería pertinente comparar un modelo multilingüe en trabajos futuros.
- La prueba de imagen-imagen empleó una imagen del propio catálogo, por lo que no demuestra generalización a fotos externas.
- El dataset es académico. Para producción se requieren fuentes técnicas verificadas, controles adicionales de seguridad y compatibilidad, evaluación más amplia y protección de datos.
- La evaluación automática RAGAS (nota extra) no se implementó; no se presentan calificaciones manuales como métricas automáticas.

## 12. Pruebas adicionales del repositorio original

Los scripts `scripts.test_validation` y `scripts.test_vector_search` permiten comprobar las reglas de esquema y los índices vectoriales con datos temporales. Ejecutarlos únicamente cuando sea necesario y sobre un entorno autorizado. La evidencia de la implementación actual se encuentra en `evidencias/` y `resultados/`.
