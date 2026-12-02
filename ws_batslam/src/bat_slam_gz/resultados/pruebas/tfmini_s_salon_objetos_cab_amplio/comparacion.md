# TFmini-S en `salon_objetos`

Datos: `/home/carlo/Bat_SLAM/ws_batslam/src/bat_slam_gz/resultados/pruebas/tfmini_s_salon_objetos_cab_amplio` (7 vueltas, 98708 puntos, 100161 mediciones sin retorno). Reducción: **media_ponderada**, σ = 0.03 m.

## Cabeceo (Paso 7): variante `amplio`

Posiciones (elevación): -63.34°, -31.67°, +0.00°, +31.67°, +63.34°; orden zigzag; servo a 800 °/s (supuesto). Una imagen 3D = 5 vueltas = 3.79 s en el dispositivo real.

Mediciones con el servo en movimiento: 4.2 % (≈ 15.2° de azimut por vuelta, en promedio). Se colocan con el ángulo leído de la articulación, pero se excluyen de la prueba de elevación.

| Posición | Elevación ordenada | Mediciones asentadas | Sensores verificados | Error máx. [°] | Imposibles | Ocluidos | ±0.1° |
|---|---|---|---|---|---|---|---|
| 0 | -63.34° | 38879 | 15/15 | 0.0240 | 7943 | 34 | **no** |
| 1 | -31.67° | 37665 | 8/15 | 0.0398 | 1386 | 21 | **no** |
| 2 | +0.00° | 18013 | 3/15 | 0.0311 | 0 | 0 | sí |
| 3 | +31.67° | 0 | 0/15 | — | 0 | 0 | — |
| 4 | +63.34° | 0 | 0/15 | — | 0 | 0 | — |

Criterio del Paso 7 (el del Paso 5 en cada posición): **NO cumple**. Ocluidos: sub-rayos cuyo punto medido cae sobre otro objeto antes de la superficie horizontal esperada (siluetas); no entran en la estimación. Imposibles: Δz/d > 1 sin oclusión (p. ej. un signo invertido).

| Servo | Puntos | Error medio | P95 | % ≤ umbral |
|---|---|---|---|---|
| asentado | 94557 | 0.0692 m | 0.4628 m | 91.1 % |
| en movimiento | 4151 | 0.0183 m | 0.0446 m | 100.0 % |

## Python (`esperado`) vs Gazebo

| Métrica | Python | Gazebo | Diferencia abs. | Criterio | ¿Cumple? |
|---|---|---|---|---|---|
| cobertura volumétrica [fracción] | 0.794 | 0.477 | 0.318 | referencia (Python sin cabeceo) | — |
| cobertura zona cercana (r ≤ 2 m, z ≤ 0.5 m) | 0.741 | 0.835 | 0.094 | referencia (Python sin cabeceo) | — |

## Error de mapa (distancia punto-superficie)

| Media | RMSE | P95 | Máx. | % ≤ 10 cm |
|---|---|---|---|---|
| 0.0671 m | 0.1963 m | 0.4138 m | 1.063 m | 91.4 % |

## Esferas de prueba (10 cm)

| Objeto | Puntos a ≤ 10 cm | ¿Detectado? |
|---|---|---|
| objetivo_h010 | 0 | **no** |
| objetivo_h050 | 0 | **no** |
| objetivo_h100 | 0 | **no** |
| objetivo_h150 | 0 | **no** |
