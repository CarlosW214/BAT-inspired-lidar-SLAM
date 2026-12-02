# TFmini-S en `salon_objetos`

Datos: `/home/carlo/Bat_SLAM/ws_batslam/src/bat_slam_gz/resultados/tfmini_s_salon_objetos_cab_guia` (3 vueltas, 51150 puntos, 0 mediciones sin retorno). Reducción: **media_ponderada**, σ = 0.03 m.

## Cabeceo (Paso 7): variante `guia`

Posiciones (elevación): +0.00°, +2.00°, +4.00°; orden zigzag; servo a 400 °/s (supuesto). Una imagen 3D = 3 vueltas = 2.27 s en el dispositivo real.

Mediciones con el servo en movimiento: 0.5 % (≈ 1.7° de azimut por vuelta, en promedio). Se colocan con el ángulo leído de la articulación, pero se excluyen de la prueba de elevación.

| Posición | Elevación ordenada | Mediciones asentadas | Sensores verificados | Error máx. [°] | Imposibles | Ocluidos | ±0.1° |
|---|---|---|---|---|---|---|---|
| 0 | +0.00° | 17010 | 11/15 | 0.0574 | 0 | 6 | sí |
| 1 | +2.00° | 16920 | 12/15 | 0.0579 | 0 | 0 | sí |
| 2 | +4.00° | 16980 | 13/15 | 0.0417 | 0 | 2 | sí |

Criterio del Paso 7 (el del Paso 5 en cada posición): **cumple**. Ocluidos: sub-rayos cuyo punto medido cae sobre otro objeto antes de la superficie horizontal esperada (siluetas); no entran en la estimación. Imposibles: Δz/d > 1 sin oclusión (p. ej. un signo invertido).

| Servo | Puntos | Error medio | P95 | % ≤ umbral |
|---|---|---|---|---|
| asentado | 50910 | 0.0340 m | 0.1263 m | 94.3 % |
| en movimiento | 240 | 0.0425 m | 0.2472 m | 88.8 % |

## Error de mapa (distancia punto-superficie)

| Media | RMSE | P95 | Máx. | % ≤ 10 cm |
|---|---|---|---|---|
| 0.0341 m | 0.0813 m | 0.1269 m | 1.176 m | 94.3 % |

## Esferas de prueba (10 cm)

| Objeto | Puntos a ≤ 10 cm | ¿Detectado? |
|---|---|---|
| objetivo_h010 | 0 | **no** |
| objetivo_h050 | 0 | **no** |
| objetivo_h100 | 0 | **no** |
| objetivo_h150 | 0 | **no** |
