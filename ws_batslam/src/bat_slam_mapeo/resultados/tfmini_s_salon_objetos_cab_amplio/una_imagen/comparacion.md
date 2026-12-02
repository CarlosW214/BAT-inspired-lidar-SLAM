# TFmini-S en `salon_objetos`

Datos: `/home/carlo/Bat_SLAM/ws_batslam/src/bat_slam_mapeo/resultados/tfmini_s_salon_objetos_cab_amplio` (1 vueltas, 28410 puntos, 0 mediciones sin retorno). Reducción: **media_ponderada**, σ = 0.03 m.

## Mapeo 3D

5 posiciones del servo: una imagen 3D tarda 3.79 s en el dispositivo real (3.8 s en total), 28410 puntos por imagen, 132 puntos/m² de superficie.

Completitud: fracción del área de las superficies reales de la sala (212 m², muestreadas cada 2.5 cm) con algún punto a ≤ d.

| d | Total | Piso, techo y paredes | Objetos |
|---|---|---|---|
| 2cm | 6.2 % | 6.3 % | 3.9 % |
| 5cm | 40.2 % | 41.0 % | 23.7 % |
| 10cm | 79.3 % | 80.9 % | 46.4 % |

Completitud a 5 cm por objeto: mesa_1 16 %, mesa_2 15 %, mesa_3 6 %, objetivo_h010 0 %, objetivo_h050 0 %, objetivo_h100 0 %, objetivo_h150 0 %, pared_xn 35 %, pared_xp 38 %, pared_yn 39 %, pared_yp 38 %, piso 41 %, poste 10 %, silla_1 41 %, silla_2 43 %, silla_3 84 %, techo 47 %

## Cabeceo (Paso 7): variante `amplio`

Posiciones (elevación): -63.34°, -31.67°, +0.00°, +31.67°, +63.34°; orden zigzag; servo a 800 °/s (supuesto). Una imagen 3D = 5 vueltas = 3.79 s en el dispositivo real.

Mediciones con el servo en movimiento: 4.2 % (≈ 15.2° de azimut por vuelta, en promedio). Se colocan con el ángulo leído de la articulación, pero se excluyen de la prueba de elevación.

| Posición | Elevación ordenada | Mediciones asentadas | Sensores verificados | Error máx. [°] | Imposibles | Ocluidos | ±0.1° |
|---|---|---|---|---|---|---|---|
| 0 | -63.34° | 5685 | 15/15 | 0.0236 | 0 | 5 | sí |
| 1 | -31.67° | 5385 | 12/15 | 0.0390 | 0 | 20 | sí |
| 2 | +0.00° | 5385 | 7/15 | 0.0263 | 0 | 1 | sí |
| 3 | +31.67° | 5385 | 15/15 | 0.0288 | 0 | 0 | sí |
| 4 | +63.34° | 5370 | 15/15 | 0.0722 | 0 | 0 | sí |

Criterio del Paso 7 (el del Paso 5 en cada posición): **cumple**. Ocluidos: sub-rayos cuyo punto medido cae sobre otro objeto antes de la superficie horizontal esperada (siluetas); no entran en la estimación. Imposibles: Δz/d > 1 sin oclusión (p. ej. un signo invertido).

| Servo | Puntos | Error medio | P95 | % ≤ umbral |
|---|---|---|---|---|
| asentado | 27210 | 0.0210 m | 0.0483 m | 98.5 % |
| en movimiento | 1200 | 0.0175 m | 0.0444 m | 99.9 % |

## Python (`esperado`) vs Gazebo

| Métrica | Python | Gazebo | Diferencia abs. | Criterio | ¿Cumple? |
|---|---|---|---|---|---|
| cobertura volumétrica [fracción] | — | 0.982 | — | referencia (Python sin cabeceo) | — |
| cobertura zona cercana (r ≤ 2 m, z ≤ 0.5 m) | — | 0.933 | — | referencia (Python sin cabeceo) | — |

## Error de mapa (distancia punto-superficie)

| Media | RMSE | P95 | Máx. | % ≤ 10 cm |
|---|---|---|---|---|
| 0.0208 m | 0.0344 m | 0.0481 m | 0.618 m | 98.6 % |

## Esferas de prueba (10 cm)

| Objeto | Puntos a ≤ 10 cm | ¿Detectado? |
|---|---|---|
| objetivo_h010 | 0 | **no** |
| objetivo_h050 | 0 | **no** |
| objetivo_h100 | 0 | **no** |
| objetivo_h150 | 0 | **no** |
