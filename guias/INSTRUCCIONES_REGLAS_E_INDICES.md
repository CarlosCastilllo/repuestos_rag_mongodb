# Instrucciones para el asistente de código: reglas de validación e índices

> **Cómo usar este archivo:** ábrelo en VS Code junto a tu asistente de IA y escribe:
> _"Lee INSTRUCCIONES_REGLAS_E_INDICES.md y ejecútalo por grupos, esperando mi confirmación entre grupo y grupo."_

---

## 1. Contexto

El proyecto ya existe: está conectado a MongoDB y `python -m scripts.init_db` crea las 15 colecciones vacías. Cada colección tiene su archivo en `app/schemas/` con dos variables pendientes:

- `REGLAS`: reglas de validación (`$jsonSchema`), hoy en `None`.
- `INDICES`: lista de índices, hoy vacía.

## 2. Objetivo de esta tarea

1. Llenar `REGLAS` en las 15 colecciones.
2. Llenar `INDICES` en las 15 colecciones.
3. Ajustar `scripts/init_db.py` para que sepa crear los tipos de índice que se usan aquí.

## 3. Lo que NO debes hacer

- No crear índices vectoriales (se hacen en una tarea aparte).
- No insertar datos en las colecciones del proyecto.
- No cambiar la estructura de carpetas ni los nombres de archivos existentes.
- No agregar API, RAG, embeddings ni chunking.
- No imprimir ni escribir credenciales.
- Edita **solo** `REGLAS` y `INDICES` de cada archivo, y lo necesario de `init_db.py`.

## 4. Reglas generales para escribir los `$jsonSchema`

- Se escriben como diccionarios de Python en la variable `REGLAS` de cada archivo.
- Usa `bsonType` (no `type`).
- Identificadores de referencia (`..._id`): `bsonType: "objectId"`.
- Fechas: `bsonType: "date"`.
- "Número" (acepta entero o decimal): `bsonType: "number"`.
- "Mayor que cero": `minimum: 0` junto con `exclusiveMinimum: true`.
- Campo que puede ser texto o nulo: `bsonType: ["string", "null"]`.
- `$jsonSchema` no soporta `format`; para formatos usa `pattern` (expresión regular).
- **No** pongas `additionalProperties: false`: se permiten campos adicionales (el esquema debe seguir siendo flexible).
- Solo van en `required` los campos que aquí se marcan como obligatorios.
- Los valores permitidos (`enum`) son exactamente los indicados, en minúsculas y con las tildes o espacios tal como aparecen.
- Pon como comentario, arriba de cada regla, el código de la regla de negocio indicado (RN-01, etc.).
- `init_db.py` ya crea las colecciones con `validationLevel="strict"` y `validationAction="error"`; no lo cambies.

## 5. Reglas de validación por colección

### Catálogo

**categorias**

- Obligatorio: `nombre` (texto, mínimo 2 caracteres).

**marcas**

- Obligatorio: `nombre` (texto).

**motos**

- Obligatorios: `marca` (texto), `modelo` (texto), `cilindraje` (número entre 50 y 1500).
- Opcionales: `anio_desde` y `anio_hasta` (enteros, mínimo 1980 si existen).

**productos** (RN-01, RN-04)

- Obligatorios: `nombre`, `categoria`, `marca`, `precio`, `stock`, `especificaciones`.
- `nombre`: texto.
- `categoria` y `marca`: objetos que **obligatoriamente** traen `_id` (objectId) y `nombre` (texto).
- `precio`: número mayor que cero.
- `stock`: número mínimo 0 (no negativo).
- `especificaciones`: objeto libre (sin propiedades definidas).
- `compatibilidad` (opcional): arreglo de objetos; cada uno obligatoriamente trae `moto_id` (objectId), `marca` (texto), `modelo` (texto), `cilindraje` (número).
- `rating_promedio` (opcional): número entre 0 y 5.
- `total_resenas` (opcional): número mínimo 0.
- `imagenes_ids` y `documentos_ids` (opcionales): arreglos de objectId.
- Atención: el campo se llama `categoria` **sin tilde**.

### Personas

**clientes**

- Obligatorios: `nombre` (texto), `telefono` (texto).
- `email` (opcional): texto que cumpla el patrón `^[^@\s]+@[^@\s]+\.[^@\s]+$`.
- `tipo` (opcional): solo `particular`, `mototaxista`, `domiciliario` o `taller`.
- `direcciones` (opcional): arreglo de máximo 5 elementos; cada uno obligatoriamente trae `alias`, `calle` y `ciudad` (texto); `principal` es opcional (booleano).

**proveedores**

- Obligatorios: `nombre` (texto), `telefono` (texto).
- `contacto`: opcional (texto).

### Venta

**pedidos** (RN-03, RN-07)

- Obligatorios: `cliente_id` (objectId), `vendedor` (texto), `canal`, `fecha` (date), `items`, `total` (número).
- `canal`: solo `mostrador` o `whatsapp`.
- `items`: arreglo con **mínimo 1** elemento; cada uno obligatoriamente trae `producto_id` (objectId), `nombre_snapshot` (texto), `precio_pagado` (número mayor que cero) y `cantidad` (número mínimo 1).
- `cupon_aplicado` (opcional): objeto con `codigo` (texto) y `descuento_pct` (número).
- `envio` (opcional): objeto con `tipo` (texto), `estado` y `guia`.
  - `estado`: solo `pendiente`, `en camino` o `entregado`.
  - `guia`: texto o nulo.
- `devoluciones` (opcional): arreglo; cada elemento obligatoriamente trae `fecha` (date), `motivo` (texto) e `items` (arreglo con mínimo 1 elemento).

**pagos** (RN-06)

- Obligatorios: `pedido_id` (objectId), `metodo`, `valor`, `estado`, `fecha` (date).
- `metodo`: solo `efectivo`, `transferencia`, `tarjeta` o `billetera digital`.
- `valor`: número mayor que cero.
- `estado`: solo `pendiente`, `aprobado` o `rechazado`.

**cupones** (RN-05)

- Obligatorios: `codigo`, `descuento_pct`, `vigente_hasta` (date), `usos_restantes`.
- `codigo`: texto de 4 a 20 caracteres que cumpla `^[A-Z0-9_-]{4,20}$`.
- `descuento_pct`: número entre 1 y 100.
- `usos_restantes`: número mínimo 0.

### Inventario y opiniones

**movimientos_inventario**

- Obligatorios: `producto_id` (objectId), `tipo`, `cantidad` (número), `fecha` (date).
- `tipo`: solo `entrada`, `salida` o `ajuste`.
- `proveedor_id` y `pedido_id`: opcionales (objectId).

**resenas**

- Obligatorios: `producto_id` (objectId), `cliente_id` (objectId), `rating`, `fecha` (date).
- `rating`: número entre 1 y 5.
- `texto` (opcional): máximo 1000 caracteres.

### Capa RAG

**documentos** (RN-08)

- Obligatorios: `titulo` (texto), `tipo`, `idioma`, `fecha` (date), `contenido_texto` (texto).
- `tipo`: solo `guia`, `ficha` o `faq`.
- `idioma`: solo `es` o `en`.
- `producto_ids` (opcional): arreglo de objectId.

**chunks** (RN-09, RN-10)

- Obligatorios: `doc_id` (objectId), `chunk_index` (número, mínimo 0), `estrategia_chunking`, `chunk_texto` (texto), `embedding`, `modelo` (texto), `fecha_ingesta` (date).
- `estrategia_chunking`: solo `fixed-size`, `sentence-aware` o `semantic`.
- `embedding`: arreglo de **exactamente 384** elementos (`minItems: 384`, `maxItems: 384`), cada uno de tipo `number`.
- `idioma` y `categoria`: opcionales (texto).

**imagenes** (RN-12)

- Obligatorios: `url` (texto), `formato`, `fecha` (date).
- `formato`: solo `jpg`, `jpeg`, `png` o `webp`.
- Debe traer `producto_id` **o** `documento_id` (al menos uno, ambos objectId): usa `anyOf` con dos `required`.
- `embedding` (opcional): si existe, arreglo de **exactamente 512** números.
- `tamano`: opcional (número).

**consultas**

- Obligatorios: `pregunta` (texto), `respuesta` (texto), `fecha` (date).
- `chunks_recuperados` (opcional): arreglo; cada elemento obligatoriamente trae `chunk_id` (objectId) y `score` (número entre 0 y 1).
- `estrategia_chunking` (opcional): solo `fixed-size`, `sentence-aware` o `semantic`. El campo va en **singular**; actualiza el comentario de `consultas.py`, que decía `estrategias_chunking`.
- `tiempos`: opcional (objeto libre).

## 6. Formato de los índices

Cada elemento de `INDICES` es un diccionario. Claves posibles:

```python
{
    "nombre": "uniq_nombre",              # obligatorio: nombre fijo del índice
    "campos": [("nombre", 1)],            # obligatorio: (campo, 1 | -1 | "text")
    "unico": True,                        # opcional
    "parcial": {"email": {"$type": "string"}},   # opcional: filtro parcial
    "pesos": {"titulo": 10, "contenido_texto": 1},  # opcional: solo índices de texto
    "idioma_por_defecto": "spanish",      # opcional: solo índices de texto
}
```

**Ajusta `scripts/init_db.py`** para traducir cada diccionario a `create_index` de pymongo (`unique`, `partialFilterExpression`, `weights`, `default_language`, `name`). Si un índice ya existe con el mismo nombre y la misma definición, no debe fallar. Si existe con el mismo nombre pero otra definición, debe capturar el error, mostrarlo en español y seguir con los demás.

## 7. Índices por colección

Todos los índices llevan el nombre indicado.

| Colección              | Nombre del índice                 | Campos                                               | Opciones                                                   |
| ---------------------- | --------------------------------- | ---------------------------------------------------- | ---------------------------------------------------------- |
| categorias             | `uniq_nombre`                     | `nombre` ↑                                           | único                                                      |
| marcas                 | `uniq_nombre`                     | `nombre` ↑                                           | único                                                      |
| motos                  | `uniq_marca_modelo_cilindraje`    | `marca` ↑, `modelo` ↑, `cilindraje` ↑                | único                                                      |
| productos              | `idx_catalogo`                    | `categoria._id` ↑, `marca._id` ↑, `precio` ↑         | —                                                          |
| productos              | `idx_compatibilidad_moto`         | `compatibilidad.moto_id` ↑                           | (multikey, automático)                                     |
| productos              | `txt_nombre`                      | `nombre` texto                                       | idioma `spanish`                                           |
| clientes               | `uniq_telefono`                   | `telefono` ↑                                         | único                                                      |
| clientes               | `uniq_email_parcial`              | `email` ↑                                            | único + parcial `{"email": {"$type": "string"}}`           |
| proveedores            | `idx_nombre`                      | `nombre` ↑                                           | —                                                          |
| pedidos                | `idx_cliente_fecha`               | `cliente_id` ↑, `fecha` ↓                            | —                                                          |
| pedidos                | `idx_items_producto`              | `items.producto_id` ↑                                | (multikey, automático)                                     |
| pedidos                | `idx_fecha`                       | `fecha` ↑                                            | —                                                          |
| pagos                  | `uniq_pedido`                     | `pedido_id` ↑                                        | único                                                      |
| cupones                | `uniq_codigo`                     | `codigo` ↑                                           | único                                                      |
| movimientos_inventario | `idx_producto_fecha`              | `producto_id` ↑, `fecha` ↓                           | —                                                          |
| movimientos_inventario | `idx_proveedor_parcial`           | `proveedor_id` ↑                                     | parcial `{"proveedor_id": {"$exists": True}}`              |
| resenas                | `idx_producto_fecha`              | `producto_id` ↑, `fecha` ↓                           | —                                                          |
| resenas                | `idx_cliente`                     | `cliente_id` ↑                                       | —                                                          |
| documentos             | `idx_fecha_idioma`                | `fecha` ↑, `idioma` ↑                                | — (lo exige el enunciado)                                  |
| documentos             | `txt_titulo_contenido`            | `titulo` texto, `contenido_texto` texto              | pesos `titulo: 10`, `contenido_texto: 1`; idioma `spanish` |
| chunks                 | `uniq_doc_estrategia_indice`      | `doc_id` ↑, `estrategia_chunking` ↑, `chunk_index` ↑ | único                                                      |
| chunks                 | `idx_estrategia_idioma_categoria` | `estrategia_chunking` ↑, `idioma` ↑, `categoria` ↑   | —                                                          |
| imagenes               | `idx_producto`                    | `producto_id` ↑                                      | —                                                          |
| imagenes               | `idx_documento`                   | `documento_id` ↑                                     | —                                                          |
| consultas              | `idx_fecha`                       | `fecha` ↑                                            | —                                                          |
| consultas              | `idx_estrategia_fecha`            | `estrategia_chunking` ↑, `fecha` ↑                   | —                                                          |

Notas:

- ↑ es `1` y ↓ es `-1`.
- MongoDB permite **un solo índice de texto por colección**; aquí hay uno en `productos` y uno en `documentos`.
- Los índices vectoriales de `chunks` e `imagenes` **no** se crean ahora.

## 8. Orden de trabajo

Trabaja por grupos. Al terminar cada uno, **detente** y avísame para que yo ejecute `python -m scripts.init_db` y confirme que funcionó antes de seguir.

1. **Grupo A, catálogo:** `categorias`, `marcas`, `motos`, `productos`. Aquí también ajustas `init_db.py` para los tipos de índice nuevos.
2. **Grupo B, personas:** `clientes`, `proveedores`.
3. **Grupo C, venta:** `pedidos`, `pagos`, `cupones`.
4. **Grupo D, inventario y opiniones:** `movimientos_inventario`, `resenas`.
5. **Grupo E, capa RAG:** `documentos`, `chunks`, `imagenes`, `consultas`.

## 9. Criterios de aceptación

- [ ] `python -m scripts.init_db` corre sin errores, y una segunda ejecución tampoco falla.
- [ ] Las 15 colecciones tienen `REGLAS` definidas y sus índices de la sección 7.
- [ ] En Atlas, en la pestaña _Indexes_ de cada colección, aparecen los índices con los nombres indicados.
- [ ] Ningún archivo contiene credenciales.

## 10. Al finalizar

Dame un resumen corto, en lenguaje sencillo, de qué reglas e índices quedaron en cada colección, y cualquier decisión que hayas tomado por tu cuenta.
