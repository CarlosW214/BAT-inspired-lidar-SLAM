# TFmini-S en `salon_objetos`

Datos: `/home/carlo/Bat_SLAM/ws_batslam/src/bat_slam_gz/resultados/tfmini_s_salon_objetos_cab_amplio` (3 vueltas, 51150 puntos, 0 mediciones sin retorno). Reducción: **media_ponderada**, σ = 0.03 m.

## Cabeceo (Paso 7): variante `amplio`

Posiciones (elevación): -31.67°, +0.00°, +31.67°; orden zigzag; servo a 400 °/s (supuesto). Una imagen 3D = 3 vueltas = 2.27 s en el dispositivo real.

Mediciones con el servo en movimiento: 7.0 % (≈ 25.2° de azimut por vuelta, en promedio). Se colocan con el ángulo leído de la articulación, pero se excluyen de la prueba de elevación.

| Posición | Elevación ordenada | Mediciones asentadas | Sensores verificados | Error máx. [°] | Imposibles | Ocluidos | ±0.1° |
|---|---|---|---|---|---|---|---|
| 0 | -31.67° | 16455 | 15/15 | 0.0391 | 0 | 16 | sí |
| 1 | +0.00° | 15255 | 11/15 | 0.0575 | 0 | 12 | sí |
| 2 | +31.67° | 15855 | 15/15 | 0.0262 | 0 | 3 | sí |

Criterio del Paso 7 (el del Paso 5 en cada posición): **cumple**. Ocluidos: sub-rayos cuyo punto medido cae sobre otro objeto antes de la superficie horizontal esperada (siluetas); no entran en la estimación. Imposibles: Δz/d > 1 sin oclusión (p. ej. un signo invertido).

| Servo | Puntos | Error medio | P95 | % ≤ umbral |
|---|---|---|---|---|
| asentado | 47565 | 0.0206 m | 0.0477 m | 97.9 % |
| en movimiento | 3585 | 0.0279 m | 0.0804 m | 95.4 % |

## Error de mapa (distancia punto-superficie)

| Media | RMSE | P95 | Máx. | % ≤ 10 cm |
|---|---|---|---|---|
| 0.0211 m | 0.0485 m | 0.0483 m | 1.012 m | 97.7 % |

## Esferas de prueba (10 cm)

| Objeto | Puntos a ≤ 10 cm | ¿Detectado? |
|---|---|---|
| objetivo_h010 | 0 | **no** |
| objetivo_h050 | 0 | **no** |
| objetivo_h100 | 0 | **no** |
| objetivo_h150 | 0 | **no** |
