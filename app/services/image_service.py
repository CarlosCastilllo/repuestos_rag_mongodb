"""
Servicio de embeddings multimodales.
Modelo CLIP: ViT-B/32.
Dimensiones: 512.
"""

from functools import lru_cache

import torch
from PIL import Image, ImageOps
from transformers import CLIPModel, CLIPProcessor

MODELO_CLIP = "openai/clip-vit-base-patch32"
DIMENSIONES_IMAGEN = 512


@lru_cache(maxsize=1)
def obtener_clip():
    modelo = CLIPModel.from_pretrained(MODELO_CLIP)
    procesador = CLIPProcessor.from_pretrained(MODELO_CLIP)

    modelo.to("cpu")
    modelo.eval()

    return modelo, procesador


def normalizar_vector(resultado):
    # Compatibilidad con versiones de Transformers.
    if isinstance(resultado, torch.Tensor):
        vector = resultado
    else:
        vector = resultado.pooler_output

    if vector.shape[-1] != DIMENSIONES_IMAGEN:
        raise ValueError("Dimensiones incorrectas")

    if not torch.isfinite(vector).all():
        raise ValueError("Embedding no válido")

    vector = torch.nn.functional.normalize(vector, p=2, dim=-1)

    return vector[0].cpu().tolist()


# ==========================================
# EMBEDDING DE IMAGEN
# ==========================================


@torch.inference_mode()
def generar_embedding_imagen(imagen):
    modelo, procesador = obtener_clip()

    if isinstance(imagen, Image.Image):
        imagen = ImageOps.exif_transpose(imagen).convert("RGB")
    else:
        with Image.open(imagen) as archivo:
            imagen = ImageOps.exif_transpose(archivo).convert("RGB")

    entradas = procesador(images=imagen, return_tensors="pt")

    resultado = modelo.get_image_features(pixel_values=entradas["pixel_values"])

    return normalizar_vector(resultado)


# ==========================================
# EMBEDDING DE TEXTO CON CLIP
# ==========================================


@torch.inference_mode()
def generar_embedding_texto_clip(texto):
    if not texto.strip():
        raise ValueError("El texto no puede estar vacío")

    modelo, procesador = obtener_clip()

    entradas = procesador(
        text=[texto], return_tensors="pt", padding=True, truncation=True, max_length=77
    )

    resultado = modelo.get_text_features(
        input_ids=entradas["input_ids"], attention_mask=entradas["attention_mask"]
    )

    return normalizar_vector(resultado)
