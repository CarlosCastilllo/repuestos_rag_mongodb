"""
API REST - Sistema RAG de repuestos.
Universidad de Caldas - Entrega 2.
"""

from io import BytesIO
from typing import Literal

from bson import ObjectId
from PIL import Image, UnidentifiedImageError

from fastapi import FastAPI, File, Form, UploadFile, HTTPException
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel, Field

from app.services.search_service import (
    buscar_texto,
    buscar_por_imagen,
    buscar_imagenes_por_texto,
)

app = FastAPI(
    title="Sistema RAG de repuestos",
    description="Busqueda semantica, hibrida y multimodal con MongoDB Atlas",
    version="1.0.0",
)


# ==========================================
# MODELOS DE SOLICITUD
# ==========================================


class FiltrosBusqueda(BaseModel):
    idioma: Literal["es", "en"] | None = None
    categoria: str | None = None
    marca: str | None = None
    tipo: str | None = None
    anio: int | None = Field(default=None, ge=1, le=9998)


class SolicitudBusqueda(BaseModel):

    query: str = Field(min_length=1, max_length=2000)

    modo: Literal["texto", "texto_imagen"] = "texto"

    estrategia_chunking: Literal["fixed-size", "sentence-aware", "semantic"] = (
        "fixed-size"
    )

    top_k: int = Field(default=5, ge=1, le=20)

    filtros: FiltrosBusqueda | None = None


# ==========================================
# CONVERSION DE DOCUMENTOS MONGODB
# ==========================================


def serializar(datos):
    return jsonable_encoder(datos, custom_encoder={ObjectId: str})


# ==========================================
# RUTA PRINCIPAL
# ==========================================


@app.get("/")
def inicio():

    return {
        "proyecto": "Sistema RAG de repuestos",
        "estado": "API activa",
        "documentacion": "/docs",
    }


# ==========================================
# BUSQUEDA SEMANTICA, HIBRIDA Y TEXTO-IMAGEN
# ==========================================


@app.post("/search")
def search(solicitud: SolicitudBusqueda):

    pregunta = solicitud.query.strip()

    if not pregunta:
        raise HTTPException(status_code=400, detail="La consulta no puede estar vacia")

    filtros = (
        solicitud.filtros.model_dump(exclude_none=True) if solicitud.filtros else {}
    )

    try:

        if solicitud.modo == "texto":

            resultados = buscar_texto(
                pregunta=pregunta,
                estrategia=solicitud.estrategia_chunking,
                top_k=solicitud.top_k,
                **filtros
            )

        else:

            if filtros:
                raise ValueError("Los filtros se aplican a la busqueda de texto")

            resultados = buscar_imagenes_por_texto(pregunta, top_k=solicitud.top_k)

        return serializar(
            {
                "consulta": pregunta,
                "modo": solicitud.modo,
                "total_resultados": len(resultados),
                "resultados": resultados,
            }
        )

    except ValueError as error:

        raise HTTPException(status_code=400, detail=str(error))


# ==========================================
# BUSQUEDA IMAGEN-IMAGEN
# ==========================================


@app.post("/search/image")
def search_image(
    archivo: UploadFile = File(...), top_k: int = Form(default=5, ge=1, le=20)
):

    limite = 10 * 1024 * 1024

    contenido = archivo.file.read(limite + 1)

    if len(contenido) > limite:
        raise HTTPException(status_code=413, detail="La imagen supera los 10 MB")

    try:

        with Image.open(BytesIO(contenido)) as original:

            imagen = original.copy()

    except (UnidentifiedImageError, OSError, Image.DecompressionBombError):

        raise HTTPException(status_code=400, detail="Archivo de imagen no valido")

    resultados = buscar_por_imagen(imagen, top_k=top_k)

    return serializar(
        {
            "archivo": archivo.filename,
            "modo": "imagen_imagen",
            "total_resultados": len(resultados),
            "resultados": resultados,
        }
    )

# ==========================================
# SISTEMA RAG
# ==========================================

from app.services.rag_service import generar_respuesta_rag


class SolicitudRAG(BaseModel):

    query: str = Field(
        min_length=1,
        max_length=2000
    )

    estrategia_chunking: Literal[
        "fixed-size",
        "sentence-aware",
        "semantic"
    ] = "fixed-size"

    top_k: int = Field(default=5, ge=1, le=20)

    filtros: FiltrosBusqueda | None = None


@app.post("/rag")
def rag(solicitud: SolicitudRAG):

    pregunta = solicitud.query.strip()

    filtros = (
        solicitud.filtros.model_dump(
            exclude_none=True
        )
        if solicitud.filtros else {}
    )

    try:

        resultado = generar_respuesta_rag(
            pregunta=pregunta,
            estrategia=solicitud.estrategia_chunking,
            top_k=solicitud.top_k,
            guardar=True,
            **filtros
        )

        return serializar(resultado)

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except RuntimeError:

        raise HTTPException(
            status_code=503,
            detail="No fue posible generar la respuesta RAG"
        )

