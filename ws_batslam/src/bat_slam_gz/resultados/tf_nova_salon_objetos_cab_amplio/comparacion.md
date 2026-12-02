# TF-Nova en `salon_objetos`

Datos: `/home/carlo/Bat_SLAM/ws_batslam/src/bat_slam_gz/resultados/tf_nova_salon_objetos_cab_amplio` (3 vueltas, 51570 puntos, 0 mediciones sin retorno). Reducción: **media_ponderada**, σ = 0.025 m.

## Cabeceo (Paso 7): variante `amplio`

Posiciones (elevación): -26.78°, +0.00°, +26.78°; orden zigzag; servo a 400 °/s (supuesto). Una imagen 3D = 3 vueltas = 1.26 s en el dispositivo real.

Mediciones con el servo en movimiento: 10.6 % (≈ 38.3° de azimut por vuelta, en promedio). Se colocan con el ángulo leído de la articulación, pero se excluyen de la prueba de elevación.

| Posición | Elevación ordenada | Mediciones asentadas | Sensores verificados | Error máx. [°] | Imposibles | Ocluidos | ±0.1° |
|---|---|---|---|---|---|---|---|
| 0 | -26.78° | 16275 | 15/15 | 0.0347 | 0 | 28 | sí |
| 1 | +0.00° | 14445 | 8/15 | 0.0047 | 0 | 11 | sí |
| 2 | +26.78° | 15360 | 15/15 | 0.0034 | 0 | 2 | sí |

Criterio del Paso 7 (el del Paso 5 en cada posición): **cumple**. Ocluidos: sub-rayos cuyo punto medido cae sobre otro objeto antes de la superficie horizontal esperada (siluetas); no entran en la estimación. Imposibles: Δz/d > 1 sin oclusión (p. ej. un signo invertido).

| Servo | Puntos | Error medio | P95 | % ≤ umbral |
|---|---|---|---|---|
| asentado | 46080 | 0.0423 m | 0.2596 m | 89.8 % |
| en movimiento | 5490 | 0.0430 m | 0.1927 m | 84.9 % |

## Error de mapa (distancia punto-superficie)

| Media | RMSE | P95 | Máx. | % ≤ 10 cm |
|---|---|---|---|---|
| 0.0423 m | 0.1024 m | 0.2463 m | 1.203 m | 89.3 % |

## Esferas de prueba (10 cm)

| Objeto | Puntos a ≤ 10 cm | ¿Detectado? |
|---|---|---|
| objetivo_h010 | 0 | **no** |
| objetivo_h050 | 1 | **no** |
| objetivo_h100 | 1 | **no** |
| objetivo_h150 | 0 | **no** |
