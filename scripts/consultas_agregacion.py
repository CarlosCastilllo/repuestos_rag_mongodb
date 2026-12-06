from pprint import pprint
from app.services.db_service import get_db


def inventario_cobertura_imagenes():

    db = get_db()

    pipeline = [
        {"$match": {"stock": {"$gt": 0}}},
        {
            "$lookup": {
                "from": "imagenes",
                "localField": "_id",
                "foreignField": "producto_id",
                "as": "imagenes_asociadas",
            }
        },
        {
            "$project": {
                "nombre": 1,
                "stock": 1,
                "total_imagenes": {"$size": "$imagenes_asociadas"},
                "con_imagen": {"$gt": [{"$size": "$imagenes_asociadas"}, 0]},
            }
        },
        {
            "$group": {
                "_id": "$con_imagen",
                "total_productos": {"$sum": 1},
                "unidades_inventario": {"$sum": "$stock"},
                "total_imagenes": {"$sum": "$total_imagenes"},
            }
        },
        {
            "$project": {
                "_id": 0,
                "estado": {"$cond": ["$_id", "Con imagen", "Sin imagen"]},
                "total_productos": 1,
                "unidades_inventario": 1,
                "total_imagenes": 1,
            }
        },
    ]

    return list(db.productos.aggregate(pipeline))


def estadisticas_chunking():

    db = get_db()

    pipeline = [
        {
            "$group": {
                "_id": "$estrategia_chunking",
                "total_chunks": {"$sum": 1},
                "promedio_tokens": {"$avg": "$num_tokens"},
                "minimo_tokens": {"$min": "$num_tokens"},
                "maximo_tokens": {"$max": "$num_tokens"},
                "documentos": {"$addToSet": "$doc_id"},
            }
        },
        {
            "$project": {
                "_id": 0,
                "estrategia": "$_id",
                "total_chunks": 1,
                "promedio_tokens": {"$round": ["$promedio_tokens", 2]},
                "minimo_tokens": 1,
                "maximo_tokens": 1,
                "total_documentos": {"$size": "$documentos"},
            }
        },
        {"$sort": {"estrategia": 1}},
    ]

    return list(db.chunks.aggregate(pipeline))


if __name__ == "__main__":

    print("\n===== INVENTARIO Y COBERTURA DE IMAGENES =====")

    pprint(inventario_cobertura_imagenes())

    print("\n===== ESTADISTICAS DE CHUNKING =====")

    pprint(estadisticas_chunking())