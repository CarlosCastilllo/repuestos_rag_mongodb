# Resumen de verificación del dataset

Generado y validado con un script de revisión (JSON, claves, rangos, conteo de palabras y temas excluidos). Validación final: **0 errores**.

## Cantidad por archivo

| Archivo | Registros |
|---|---|
| categorias.json | 10 |
| marcas.json | 25 |
| motos.json | 29 |
| proveedores.json | 7 |
| productos.json | 60 |
| documentos_01.json | 19 |
| documentos_02.json | 19 |
| documentos_03.json | 18 |
| documentos_04.json | 18 |
| documentos_05.json | 18 |
| documentos_06.json | 18 |
| imagenes.json | 63 |
| **Total documentos** | **110** |

## Documentos por tipo

| Valor | Documentos |
|---|---|
| guia | 45 |
| ficha_tecnica | 35 |
| pregunta_frecuente | 30 |

## Documentos por idioma

| Valor | Documentos |
|---|---|
| es | 90 |
| en | 20 |

## Documentos por categoría

| Valor | Documentos |
|---|---|
| lubricantes | 26 |
| frenos | 22 |
| transmision | 10 |
| llantas | 10 |
| motor | 9 |
| electrico | 9 |
| suspension | 7 |
| filtros | 6 |
| iluminacion | 6 |
| accesorios | 5 |

## Documentos por año

| Año | Documentos |
|---|---|
| 2023 | 27 |
| 2024 | 30 |
| 2025 | 28 |
| 2026 | 25 |

## Longitud de contenido_texto

| Rango | Documentos |
|---|---|
| Cortos (150 a 300 palabras) | 33 |
| Medianos (400 a 800) | 50 |
| Largos (900 a 1.500) | 27 |

## Guías de lubricantes en español de 2025: 6

- guia_cambio_aceite_125cc
- guia_tipos_aceite_mineral_semisintetico_sintetico
- guia_mantenimiento_general_aceite_frenos_cadena
- guia_aceite_clima_calido_colombia
- guia_cambio_aceite_paso_a_paso_filtro
- guia_almacenamiento_moto_parada_aceite

## Comprobaciones
- Todas las claves referenciadas existen: categoria_clave, marca_clave y compatibilidad de productos; marca de motos; productos_relacionados de documentos; producto_clave y documento_clave de imágenes. Las marcas de metadatos.marca aparecen en el texto del documento.
- Cada imagen tiene exactamente un padre: 49 con producto_clave y 14 con documento_clave, ninguna con ambos ni sin ninguno.
- Ningún documento menciona SOAT, impuestos, multas, comparendos, tránsito, pólizas ni licencias de conducción (consulta 10).
- Sin _id, $oid ni embeddings. Nombres de campos sin tildes. Fechas YYYY-MM-DD. Precios y stock enteros.

## URL de imágenes no verificadas
Desde este entorno no se pudo hacer la petición HTTP a commons.wikimedia.org (el proxy bloquea el dominio). Todos los nombres de archivo salen de páginas File: de Wikimedia Commons que el buscador web devolvió como existentes (no se inventó ninguno), pero **ninguna de las 63 URL quedó verificada por HTTP**, y licencia y autor no se incluyeron porque no se pudieron leer de la página. Lista completa:

- img_pastillas_freno_01: https://commons.wikimedia.org/wiki/Special:FilePath/Brake_pads.JPG?width=800
- img_pastillas_freno_02: https://commons.wikimedia.org/wiki/Special:FilePath/Brake_pad.jpg?width=800
- img_pastillas_freno_03: https://commons.wikimedia.org/wiki/Special:FilePath/Disc_brake_pads.JPG?width=800
- img_pastillas_freno_04: https://commons.wikimedia.org/wiki/Special:FilePath/Performance_Disk_Brake_Pads.jpg?width=800
- img_bandas_freno_01: https://commons.wikimedia.org/wiki/Special:FilePath/Brake_shoes.jpg?width=800
- img_bandas_freno_02: https://commons.wikimedia.org/wiki/Special:FilePath/Brake_shoe.jpg?width=800
- img_cambio_pastillas_01: https://commons.wikimedia.org/wiki/Special:FilePath/Replacing_brake_pads_140205-A-GJ352-044.jpg?width=800
- img_disco_freno_01: https://commons.wikimedia.org/wiki/Special:FilePath/Brembo_Disc_brake.jpg?width=800
- img_disco_freno_02: https://commons.wikimedia.org/wiki/Special:FilePath/Disc_brake.jpg?width=800
- img_disco_freno_03: https://commons.wikimedia.org/wiki/Special:FilePath/Disc_brake_worn-out_rotor.jpg?width=800
- img_disco_freno_04: https://commons.wikimedia.org/wiki/Special:FilePath/Disk_brake_dsc03682.jpg?width=800
- img_disco_freno_05: https://commons.wikimedia.org/wiki/Special:FilePath/Discbrake.jpg?width=800
- img_pinza_freno_01: https://commons.wikimedia.org/wiki/Special:FilePath/Brake_calipers.jpg?width=800
- img_freno_tambor_01: https://commons.wikimedia.org/wiki/Special:FilePath/Drum_brake.jpg?width=800
- img_freno_tambor_02: https://commons.wikimedia.org/wiki/Special:FilePath/Honda_RCB_front_ventilated_drum_brake.jpg?width=800
- img_freno_tambor_03: https://commons.wikimedia.org/wiki/Special:FilePath/W800_drum_brake.jpg?width=800
- img_cadena_01: https://commons.wikimedia.org/wiki/Special:FilePath/R1_Chain.jpg?width=800
- img_cadena_02: https://commons.wikimedia.org/wiki/Special:FilePath/Roller_chain_of_bike_by_ENUMA_CHAIN_MFG._CO.%EF%BC%8CLTD.jpg?width=800
- img_kit_arrastre_01: https://commons.wikimedia.org/wiki/Special:FilePath/Spur_sprocket.JPG?width=800
- img_bujia_01: https://commons.wikimedia.org/wiki/Special:FilePath/NGK-plugs.jpg?width=800
- img_bujia_02: https://commons.wikimedia.org/wiki/Special:FilePath/Sparkplug.jpg?width=800
- img_bujia_03: https://commons.wikimedia.org/wiki/Special:FilePath/Spark_plug.jpg?width=800
- img_bujia_04: https://commons.wikimedia.org/wiki/Special:FilePath/Spark-plug01.jpeg?width=800
- img_bujia_05: https://commons.wikimedia.org/wiki/Special:FilePath/Spark_plugs.jpg?width=800
- img_bujia_06: https://commons.wikimedia.org/wiki/Special:FilePath/Spark_plugs_3.jpg?width=800
- img_calibrador_bujia_01: https://commons.wikimedia.org/wiki/Special:FilePath/Spark_plug_gauge.jpg?width=800
- img_llanta_01: https://commons.wikimedia.org/wiki/Special:FilePath/Motorcycle_tyre_stack.jpg?width=800
- img_llanta_02: https://commons.wikimedia.org/wiki/Special:FilePath/Tire_tread.jpg?width=800
- img_llanta_03: https://commons.wikimedia.org/wiki/Special:FilePath/Pirelli_Tire_Range_(52849596009).jpg?width=800
- img_llanta_04: https://commons.wikimedia.org/wiki/Special:FilePath/Tire_Tread_(4045722669).jpg?width=800
- img_llanta_05: https://commons.wikimedia.org/wiki/Special:FilePath/Tire_tread_.jpg?width=800
- img_llanta_pinchazo_01: https://commons.wikimedia.org/wiki/Special:FilePath/Nail_in_Tire_Treads_(53036739460).jpg?width=800
- img_filtro_aceite_01: https://commons.wikimedia.org/wiki/Special:FilePath/New_motorcycle_oil_filter_Hiflo_Filtro.jpg?width=800
- img_filtro_aceite_02: https://commons.wikimedia.org/wiki/Special:FilePath/Old_motorcycle_engine_oil_filter_Hiflo_Filtro.jpg?width=800
- img_filtro_aceite_03: https://commons.wikimedia.org/wiki/Special:FilePath/Engine_oil_filter_cutaway.JPG?width=800
- img_filtro_aire_01: https://commons.wikimedia.org/wiki/Special:FilePath/Dirty-air-filter.jpg?width=800
- img_bateria_01: https://commons.wikimedia.org/wiki/Special:FilePath/Lead-acid_battery_for_motorcycle.jpg?width=800
- img_bateria_02: https://commons.wikimedia.org/wiki/Special:FilePath/12V_7.5_Ah_Lead_Acid_Battery.JPG?width=800
- img_bateria_03: https://commons.wikimedia.org/wiki/Special:FilePath/Akumulator.jpg?width=800
- img_bateria_04: https://commons.wikimedia.org/wiki/Special:FilePath/Lead_Acid_Battery.jpg?width=800
- img_bateria_05: https://commons.wikimedia.org/wiki/Special:FilePath/20131001_105550_Lead_Acid.jpg?width=800
- img_moto_ybr125_01: https://commons.wikimedia.org/wiki/Special:FilePath/Yamaha_YBR_125_01.jpg?width=800
- img_moto_pulsar_ns200_01: https://commons.wikimedia.org/wiki/Special:FilePath/Bj_Pulsar_NS_200.jpg?width=800
- img_moto_pulsar_ns200_02: https://commons.wikimedia.org/wiki/Special:FilePath/Bajaj_Pulsar_200_ns_grey_and_red.jpg?width=800
- img_moto_duke390_01: https://commons.wikimedia.org/wiki/Special:FilePath/Ktm_duke_390.jpg?width=800
- img_moto_boxer_01: https://commons.wikimedia.org/wiki/Special:FilePath/Bajaj_Boxer_S.JPG?width=800
- img_moto_apache_01: https://commons.wikimedia.org/wiki/Special:FilePath/Apache_RTR_160.jpg?width=800
- img_motor_01: https://commons.wikimedia.org/wiki/Special:FilePath/Detail_view_of_a_large_single-cylinder_air-cooled_motorcycle_engine.jpg?width=800
- img_motor_02: https://commons.wikimedia.org/wiki/Special:FilePath/Ducati_125S_engine_DM.JPG?width=800
- img_motor_03: https://commons.wikimedia.org/wiki/Special:FilePath/Motorcycle_engine_9_2012.jpg?width=800
- img_motor_04: https://commons.wikimedia.org/wiki/Special:FilePath/Motorcycles-Honda-MVX250F-Engine_01.JPG?width=800
- img_motor_05: https://commons.wikimedia.org/wiki/Special:FilePath/Cutaway_of_motorcycle_inline-four_engine1.jpg?width=800
- img_bombillo_h4_01: https://commons.wikimedia.org/wiki/Special:FilePath/H4neu.JPG?width=800
- img_bombillo_h4_02: https://commons.wikimedia.org/wiki/Special:FilePath/Lampe_h4.jpg?width=800
- img_bombillo_bilux_01: https://commons.wikimedia.org/wiki/Special:FilePath/Bilux.jpg?width=800
- img_farola_01: https://commons.wikimedia.org/wiki/Special:FilePath/Honda_Zoomer_Headlight.JPG?width=800
- img_farola_led_01: https://commons.wikimedia.org/wiki/Special:FilePath/Kawasaki_Z800_Projector_LED_headlamp.jpg?width=800
- img_luz_moto_01: https://commons.wikimedia.org/wiki/Special:FilePath/Motorcycle_light_(Unsplash).jpg?width=800
- img_embrague_01: https://commons.wikimedia.org/wiki/Special:FilePath/Clutch_discs.jpg?width=800
- img_embrague_02: https://commons.wikimedia.org/wiki/Special:FilePath/Motorcycle_clutch.jpg?width=800
- img_aceite_01: https://commons.wikimedia.org/wiki/Special:FilePath/Motor_oil_bottles_variousbrands.jpg?width=800
- img_aceite_02: https://commons.wikimedia.org/wiki/Special:FilePath/Motor_oil_refill_with_funnel.JPG?width=800
- img_amortiguador_01: https://commons.wikimedia.org/wiki/Special:FilePath/Triumph_Bobber_2017_gray_rear_shock_right.jpg?width=800
