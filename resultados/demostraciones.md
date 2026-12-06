# Demostraciones del sistema RAG

Proyecto: sistema RAG NoSQL para repuestos de motocicletas.

Se documentan los cinco casos de la sección 7 de la guía del proyecto. Las pruebas previas en Swagger y el experimento ya realizado constituyen las evidencias. Los resultados de generación pertenecen a un prototipo académico y no son instrucciones de mantenimiento validadas.

## 1. Búsqueda semántica (texto-texto)

- Endpoint: `POST /search`.
- Consulta: ¿Qué documentos hablan sobre el mantenimiento del sistema de frenos?
- Modo: `texto`; estrategia: `sentence-aware`; `top_k`: 5.
- Resultado observado en Swagger: HTTP 200, cinco fragmentos.
- Evidencia complementaria: consulta 1, estrategia `sentence-aware`, en [el experimento original](experimento_chunking_20261206_123057.json). Recuperó cinco fragmentos, entre ellos tres de la guía completa de mantenimiento de frenos. El mejor puntaje fue 0,8149 en esa ejecución del experimento. El LLM se abstuvo, por lo que este caso demuestra recuperación, no éxito de generación.

## 2. Búsqueda híbrida

- Endpoint: `POST /search`.
- Consulta: Guías en español sobre aceites publicadas en 2025.
- Modo: `texto`; estrategia: `semantic`; `top_k`: 5.
- Filtros: `idioma=es`, `categoria=lubricantes`, `tipo=guia`, `anio=2025`.
- Resultado observado en Swagger: HTTP 200 y cinco fragmentos.
- Evidencia complementaria: consulta 4 del experimento, estrategia `semantic`: cinco fragmentos de cuatro documentos distintos; todos cumplen los cuatro filtros. El resultado no es una enumeración exhaustiva de todas las guías de la base.

## 3. Búsqueda multimodal

- Imagen-imagen: `POST /search/image`, archivo `bateria_03.jpg`, `top_k=5`. En Swagger se observaron cinco resultados, con puntaje 1 para la misma imagen del catálogo.
- Texto-imagen: `POST /search`, modo `texto_imagen`, consulta `motorcycle brake pads`, `top_k=5`. Se observaron cinco resultados.
- Interpretación: se verifica la integración del espacio vectorial CLIP en ambas modalidades. La coincidencia de una imagen consigo misma no constituye una evaluación independiente de generalización a fotografías externas.
- Evidencia: capturas de Swagger de ambas pruebas.

## 4. RAG complejo

- Consulta 7 del experimento: ¿Qué aceite y qué banda de freno necesito para una moto de 125 cc que uso a diario en la ciudad?
- Servicio utilizado: `generar_respuesta_rag`, también integrado en `POST /rag`.
- Estrategia: `fixed-size`; `top_k=5`; modelo: `llama3.2:3b`.
- Resultado: cinco fragmentos recuperados, tres referencias de fuente y tiempo total de 94.894,52 ms. El registro tiene ID `6b15a02a9bd9f12bb8c5740e`.
- Se recuperaron fuentes de lubricantes y frenos, pero la respuesta presentó repeticiones, cobertura parcial y problemas de fundamentación. No debe utilizarse como recomendación mecánica real.
- Evidencia: registro de la consulta 7 en el JSON original. Esta ejecución se hizo por el servicio Python, no mediante una nueva solicitud HTTP.

## 5. Comparativo de chunking

- Consulta 3: ¿Cuál es la diferencia entre aceite mineral, semisintético y sintético?
- Configuración: `top_k=5`, `numCandidates=100`, modelo de embeddings `all-MiniLM-L6-v2`, modelo LLM `llama3.2:3b`.

| Estrategia     | Chunks recuperados | Puntaje máximo | Tiempo total |
| -------------- | -----------------: | -------------: | -----------: |
| fixed-size     |                  5 |         0,8755 |     125,60 s |
| sentence-aware |                  5 |         0,8724 |      98,70 s |
| semantic       |                  5 |         0,9313 |      69,33 s |

Semantic recuperó cuatro fragmentos de la guía comparativa, frente a dos en cada una de las demás estrategias. Esto no implica que la respuesta generada sea completamente correcta: las tres presentan limitaciones de contenido o redacción.

Evidencias: [experimento completo](experimento_chunking_20261206_123057.json) y [evaluación cualitativa propuesta](evaluacion_chunking_20261206.json). Las calificaciones requieren validación del equipo.

## Capturas por organizar

Las evidencias estan en la carpeta de resultados/evidencia, alli encontraran 6 imagenes que demuestran que se hicieron las pruebas correspondientes