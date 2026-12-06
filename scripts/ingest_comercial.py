"""Datos comerciales ficticios para la Entrega 2 de repuestos_rag.

Desde la raíz del repositorio:
  python -m scripts.ingest_comercial            # vista previa, solo lectura
  python -m scripts.ingest_comercial --aplicar  # escritura transaccional

No borra datos ni vuelve a cargar el catálogo. Requiere las seis colecciones
comerciales vacías. Las compras y ventas simuladas se compensan (stock neto 0).
"""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from decimal import Decimal, ROUND_HALF_UP
from hashlib import sha256
from random import Random

from bson import ObjectId

ORIGEN = "demo_academica_e2_v1"
COLECCIONES = ("clientes", "cupones", "pedidos", "pagos", "resenas",
               "movimientos_inventario")
PROVEEDOR_POR_CATEGORIA = {
    "lubricantes": "Distribuidora de Lubricantes del Eje",
    "frenos": "Frenos y Embragues Manizales S.A.S.",
    "motor": "Repuestos Moteros de Colombia S.A.S.",
    "suspension": "Repuestos Moteros de Colombia S.A.S.",
    "filtros": "Repuestos Moteros de Colombia S.A.S.",
    "llantas": "Importadora Andina de Llantas",
    "electrico": "Eléctricos y Baterías del Café",
    "iluminacion": "Eléctricos y Baterías del Café",
    "transmision": "Transmisiones Antioquia Ltda.",
    "accesorios": "Accesorios y Cascos Pereira",
}


def oid(tipo, numero):
    return ObjectId(sha256(f"{ORIGEN}:{tipo}:{numero}".encode()).hexdigest()[:24])


def documento(clase, numero, **campos):
    return {"_id": oid(clase, numero), "origen_datos": ORIGEN, **campos}


def fecha(dia):
    return datetime(2026, 10, dia, 15, tzinfo=timezone.utc)


def cop(valor):
    return int(Decimal(str(valor)).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def preparar(productos, proveedores):
    rng = Random(2026)
    datos = {nombre: [] for nombre in COLECCIONES}
    productos = sorted(productos, key=lambda p: str(p["_id"]))
    proveedores = {p["nombre"]: p["_id"] for p in proveedores}
    if len(productos) < 2:
        raise ValueError("Se requieren al menos dos productos del catálogo.")
    for p in productos:
        if p["stock"] < 0 or p["precio"] <= 0 or cop(p["precio"]) != p["precio"]:
            raise ValueError("Catálogo inválido para esta simulación en COP enteros.")
        if p.get("total_resenas", 0) or p.get("rating_promedio", 0):
            raise ValueError("Hay resúmenes previos de reseñas. Revisarlos antes de cargar.")
        nombre = PROVEEDOR_POR_CATEGORIA.get(p["categoria"]["nombre"])
        if nombre not in proveedores:
            raise ValueError(f"Falta proveedor de ejemplo para {p['categoria']['nombre']}.")

    for i in range(1, 31):
        datos["clientes"].append(documento("cliente", i,
            nombre=f"Cliente ficticio {i:03d}", telefono=f"DEMO-{i:04d}",
            correo=f"cliente{i:03d}@example.invalid",
            tipo=["particular", "mototaxista", "domiciliario", "taller"][(i-1)%4],
            direcciones=[{"alias": "Casa", "calle": f"Dirección ficticia {i}",
                          "ciudad": "Manizales", "principal": True}]))

    for i in range(1, 11):
        datos["cupones"].append(documento("cupon", i,
            codigo=f"DEMOE2-{i:02d}", descuento_pct=[5, 10, 15][(i-1)%3],
            vigencia={"desde": fecha(1), "hasta": datetime(2026,12,31,23,59,59,tzinfo=timezone.utc)},
            usos_restantes=20))

    vinculos = defaultdict(set)
    ratings = defaultdict(list)
    mov = 0
    for i in range(1, 51):
        cliente = datos["clientes"][(i-1)%30]
        momento = fecha(5+(i-1)//2) + timedelta(minutes=(i%2)*30)
        pedido = documento("pedido", i, cliente_id=cliente["_id"],
            vendedor=f"Vendedor ficticio {1+(i%3)}",
            canal="whatsapp" if i%2 else "mostrador", fecha=momento,
            items=[], envio={"tipo": "domicilio" if i%2 else "mostrador",
                              "estado": "entregado", "guia": None}, devoluciones=[])
        # 10 pedidos tienen dos productos: 60 ítems y 120 movimientos.
        elegidos = rng.sample(productos, 2 if i%5==0 else 1)
        for p in elegidos:
            cantidad = rng.randint(1,3)
            pedido["items"].append({"producto_id": p["_id"],
                "nombre_snapshot": p["nombre"], "precio_pagado": cop(p["precio"]),
                "cantidad": cantidad})
            proveedor_id = proveedores[PROVEEDOR_POR_CATEGORIA[p["categoria"]["nombre"]]]
            vinculos[proveedor_id].add(p["_id"])
            mov += 1
            datos["movimientos_inventario"].append(documento("movimiento", mov,
                producto_id=p["_id"], tipo="entrada", cantidad=cantidad,
                proveedor_id=proveedor_id, fecha=momento-timedelta(days=1)))
            mov += 1
            datos["movimientos_inventario"].append(documento("movimiento", mov,
                producto_id=p["_id"], tipo="salida", cantidad=cantidad,
                pedido_id=pedido["_id"], fecha=momento))
        bruto = sum(x["precio_pagado"]*x["cantidad"] for x in pedido["items"])
        descuento = 0
        if i%2==0:
            cupon = datos["cupones"][(i//2-1)%10]
            if not (cupon["vigencia"]["desde"] <= momento <= cupon["vigencia"]["hasta"]) or cupon["usos_restantes"] <= 0:
                raise ValueError("Cupón no válido en fecha de pedido.")
            cupon["usos_restantes"] -= 1
            pedido["cupon_aplicado"] = {"cupon_id": cupon["_id"],
                "codigo": cupon["codigo"], "descuento_pct": cupon["descuento_pct"]}
            descuento = cop(Decimal(bruto)*Decimal(cupon["descuento_pct"])/100)
        pedido["total"] = bruto-descuento
        datos["pedidos"].append(pedido)
        datos["pagos"].append(documento("pago", i, pedido_id=pedido["_id"],
            metodo=["efectivo", "transferencia", "tarjeta", "billetera digital"][(i-1)%4],
            valor=pedido["total"], estado="aprobado", fecha=momento+timedelta(minutes=5)))
        if i <= 40:
            p = elegidos[0]
            calificacion = rng.randint(3,5)
            ratings[p["_id"]].append(calificacion)
            datos["resenas"].append(documento("resena", i, producto_id=p["_id"],
                cliente_id=cliente["_id"], calificacion=calificacion,
                texto="Reseña ficticia para pruebas académicas.", fecha=momento+timedelta(days=2)))
    validar(datos)
    return datos, vinculos, ratings


def validar(datos):
    esperados = (30,10,50,50,40,120)
    if tuple(len(datos[n]) for n in COLECCIONES) != esperados:
        raise ValueError("Conteos de prueba incorrectos.")
    clientes = {c["_id"] for c in datos["clientes"]}
    cupones = {c["_id"]: c for c in datos["cupones"]}
    pedidos = {p["_id"]: p for p in datos["pedidos"]}
    if Counter(p["pedido_id"] for p in datos["pagos"]) != Counter({k:1 for k in pedidos}):
        raise ValueError("Debe existir un pago por pedido.")
    for pago in datos["pagos"]:
        p = pedidos[pago["pedido_id"]]
        if pago["valor"] != p["total"] or p["cliente_id"] not in clientes:
            raise ValueError("Pago o cliente inconsistente.")
    usos = Counter()
    salidas = Counter()
    for p in pedidos.values():
        bruto = sum(x["precio_pagado"]*x["cantidad"] for x in p["items"])
        c = p.get("cupon_aplicado")
        if c:
            usos[c["cupon_id"]] += 1
            bruto -= cop(Decimal(bruto)*Decimal(c["descuento_pct"])/100)
        if bruto != p["total"] or bruto <= 0:
            raise ValueError("Total incorrecto.")
        for x in p["items"]:
            salidas[(p["_id"], x["producto_id"])] += x["cantidad"]
    for k,c in cupones.items():
        if c["usos_restantes"] != 20-usos[k]:
            raise ValueError("Usos de cupón incorrectos.")
    balance = Counter()
    salida_real = Counter()
    for m in sorted(datos["movimientos_inventario"], key=lambda m: m["fecha"]):
        signo = 1 if m["tipo"]=="entrada" else -1
        balance[m["producto_id"]] += signo*m["cantidad"]
        if balance[m["producto_id"]] < 0:
            raise ValueError("Inventario histórico simulado negativo.")
        if signo == -1:
            salida_real[(m["pedido_id"], m["producto_id"])] += m["cantidad"]
    if any(balance.values()) or salida_real != salidas:
        raise ValueError("Movimientos no concuerdan con las ventas.")


def construir(db, session=None):
    existentes = {n: db[n].count_documents({}, session=session) for n in COLECCIONES}
    if any(existentes.values()):
        raise ValueError(f"Carga cancelada: hay datos comerciales existentes: {existentes}. No se sobrescribirá nada.")
    productos = list(db.productos.find({}, {"nombre":1,"categoria":1,"precio":1,"stock":1,
        "rating_promedio":1,"total_resenas":1}, session=session))
    proveedores = list(db.proveedores.find({}, {"nombre":1}, session=session))
    return preparar(productos, proveedores)


def aplicar(db, session):
    datos, vinculos, ratings = construir(db, session)
    for nombre in COLECCIONES:
        db[nombre].insert_many(datos[nombre], session=session)
    for proveedor, ids in vinculos.items():
        db.proveedores.update_one({"_id": proveedor}, {"$addToSet": {
            "productos_ids": {"$each": sorted(ids, key=str)}}}, session=session)
    for producto, notas in ratings.items():
        db.productos.update_one({"_id": producto}, {"$set": {
            "rating_promedio": round(sum(notas)/len(notas),2),
            "total_resenas": len(notas)}}, session=session)
    return datos


def main():
    from app.services.db_service import get_client, get_db
    from pymongo.errors import PyMongoError
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--aplicar", action="store_true", help="Escribir en la base compartida.")
    args = parser.parse_args()
    db = get_db()
    try:
        if args.aplicar:
            with get_client().start_session() as session:
                datos = session.with_transaction(lambda s: aplicar(db,s))
            print("Carga comercial confirmada.")
        else:
            datos, _, _ = construir(db)
            print("VISTA PREVIA: no se modificó MongoDB.")
        for nombre in COLECCIONES:
            print(f"{nombre}: {len(datos[nombre])} registros")
        print("Total:", sum(map(len, datos.values())))
        print("Integridad: pagos, cupones, totales y movimientos verificados.")
        print("Stock neto: 0; se conservan las existencias actuales.")
        print("Datos ficticios: demo_academica_e2_v1.")
    except ValueError as e:
        print(f"Carga cancelada: {e}")
        raise SystemExit(1)
    except PyMongoError as e:
        print(f"No se confirmó la carga ({type(e).__name__}). Verificar la base antes de repetir.")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
