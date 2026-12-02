# TF-Nova en `salon_objetos`

Datos: `/home/carlo/Bat_SLAM/ws_batslam/src/bat_slam_gz/resultados/tf_nova_salon_objetos_cab_guia` (3 vueltas, 51570 puntos, 0 mediciones sin retorno). Reducción: **media_ponderada**, σ = 0.025 m.

## Cabeceo (Paso 7): variante `guia`

Posiciones (elevación): +0.00°, +2.00°, +4.00°; orden zigzag; servo a 400 °/s (supuesto). Una imagen 3D = 3 vueltas = 1.26 s en el dispositivo real.

Mediciones con el servo en movimiento: 0.9 % (≈ 3.1° de azimut por vuelta, en promedio). Se colocan con el ángulo leído de la articulación, pero se excluyen de la prueba de elevación.

| Posición | Elevación ordenada | Mediciones asentadas | Sensores verificados | Error máx. [°] | Imposibles | Ocluidos | ±0.1° |
|---|---|---|---|---|---|---|---|
| 0 | +0.00° | 17115 | 9/15 | 0.0047 | 0 | 9 | sí |
| 1 | +2.00° | 16965 | 10/15 | 0.0044 | 0 | 10 | sí |
| 2 | +4.00° | 17040 | 10/15 | 0.0028 | 0 | 0 | sí |

Criterio del Paso 7 (el del Paso 5 en cada posición): **cumple**. Ocluidos: sub-rayos cuyo punto medido cae sobre otro objeto antes de la superficie horizontal esperada (siluetas); no entran en la estimación. Imposibles: Δz/d > 1 sin oclusión (p. ej. un signo invertido).

| Servo | Puntos | Error medio | P95 | % ≤ umbral |
|---|---|---|---|---|
| asentado | 51120 | 0.0810 m | 0.3497 m | 78.0 % |
| en movimiento | 450 | 0.0218 m | 0.0491 m | 100.0 % |

## Error de mapa (distancia punto-superficie)

| Media | RMSE | P95 | Máx. | % ≤ 10 cm |
|---|---|---|---|---|
| 0.0805 m | 0.1626 m | 0.3485 m | 1.230 m | 78.2 % |

## Esferas de prueba (10 cm)

| Objeto | Puntos a ≤ 10 cm | ¿Detectado? |
|---|---|---|
| objetivo_h010 | 0 | **no** |
| objetivo_h050 | 5 | sí |
| objetivo_h100 | 3 | sí |
| objetivo_h150 | 0 | **no** |
