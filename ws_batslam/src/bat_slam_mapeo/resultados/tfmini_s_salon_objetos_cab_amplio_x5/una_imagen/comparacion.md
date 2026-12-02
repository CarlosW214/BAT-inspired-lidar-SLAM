# TFmini-S en `salon_objetos`

Datos: `/home/carlo/Bat_SLAM/ws_batslam/src/bat_slam_mapeo/resultados/tfmini_s_salon_objetos_cab_amplio_x5` (1 vueltas, 142050 puntos, 0 mediciones sin retorno). Reducción: **media_ponderada**, σ = 0.03 m.

## Mapeo 3D

25 posiciones del servo: una imagen 3D tarda 18.94 s en el dispositivo real (18.9 s en total), 142050 puntos por imagen, 662 puntos/m² de superficie.

Completitud: fracción del área de las superficies reales de la sala (212 m², muestreadas cada 2.5 cm) con algún punto a ≤ d.

| d | Total | Piso, techo y paredes | Objetos |
|---|---|---|---|
| 2cm | 25.5 % | 26.0 % | 14.1 % |
| 5cm | 86.0 % | 87.6 % | 51.5 % |
| 10cm | 95.5 % | 96.3 % | 78.8 % |

Completitud a 5 cm por objeto: mesa_1 62 %, mesa_2 59 %, mesa_3 21 %, objetivo_h010 14 %, objetivo_h050 0 %, objetivo_h100 0 %, objetivo_h150 0 %, pared_xn 88 %, pared_xp 93 %, pared_yn 90 %, pared_yp 87 %, piso 80 %, poste 26 %, silla_1 63 %, silla_2 64 %, silla_3 92 %, techo 92 %

## Cabeceo (Paso 7): variante `amplio_x5`

Posiciones (elevación): -63.34°, -62.92°, -62.50°, -62.08°, -61.66°, -31.67°, -31.25°, -30.83°, -30.41°, -29.99°, +0.00°, +0.42°, +0.84°, +1.26°, +1.68°, +31.67°, +32.09°, +32.51°, +32.93°, +33.35°, +63.34°, +63.76°, +64.18°, +64.60°, +65.02°; orden zigzag; servo a 800 °/s (supuesto). Una imagen 3D = 25 vueltas = 18.94 s en el dispositivo real.

Mediciones con el servo en movimiento: 1.0 % (≈ 3.6° de azimut por vuelta, en promedio). Se colocan con el ángulo leído de la articulación, pero se excluyen de la prueba de elevación.

| Posición | Elevación ordenada | Mediciones asentadas | Sensores verificados | Error máx. [°] | Imposibles | Ocluidos | ±0.1° |
|---|---|---|---|---|---|---|---|
| 0 | -63.34° | 5685 | 15/15 | 0.0236 | 0 | 3 | sí |
| 1 | -62.92° | 5670 | 15/15 | 0.0239 | 0 | 12 | sí |
| 2 | -62.50° | 5670 | 15/15 | 0.0236 | 0 | 1 | sí |
| 3 | -62.08° | 5685 | 15/15 | 0.0236 | 0 | 10 | sí |
| 4 | -61.66° | 5670 | 15/15 | 0.0237 | 0 | 1 | sí |
| 5 | -31.67° | 5400 | 12/15 | 0.0392 | 0 | 10 | sí |
| 6 | -31.25° | 5670 | 12/15 | 0.0391 | 0 | 10 | sí |
| 7 | -30.83° | 5670 | 12/15 | 0.0338 | 0 | 11 | sí |
| 8 | -30.41° | 5685 | 12/15 | 0.0260 | 0 | 11 | sí |
| 9 | -29.99° | 5670 | 11/15 | 0.0383 | 0 | 13 | sí |
| 10 | +0.00° | 5400 | 7/15 | 0.0264 | 0 | 0 | sí |
| 11 | +0.42° | 5670 | 7/15 | 0.0266 | 0 | 1 | sí |
| 12 | +0.84° | 5685 | 7/15 | 0.0263 | 0 | 0 | sí |
| 13 | +1.26° | 5685 | 7/15 | 0.0265 | 0 | 0 | sí |
| 14 | +1.68° | 5655 | 7/15 | 0.0267 | 0 | 0 | sí |
| 15 | +31.67° | 5385 | 15/15 | 0.0289 | 0 | 0 | sí |
| 16 | +32.09° | 5670 | 15/15 | 0.0290 | 0 | 0 | sí |
| 17 | +32.51° | 5685 | 15/15 | 0.0300 | 0 | 0 | sí |
| 18 | +32.93° | 5655 | 15/15 | 0.0296 | 0 | 0 | sí |
| 19 | +33.35° | 5670 | 15/15 | 0.0298 | 0 | 0 | sí |
| 20 | +63.34° | 5355 | 15/15 | 0.0756 | 0 | 0 | sí |
| 21 | +63.76° | 5670 | 15/15 | 0.0345 | 0 | 0 | sí |
| 22 | +64.18° | 5640 | 15/15 | 0.0419 | 0 | 0 | sí |
| 23 | +64.60° | 5670 | 15/15 | 0.0401 | 0 | 0 | sí |
| 24 | +65.02° | 5670 | 15/15 | 0.0995 | 0 | 0 | sí |

Criterio del Paso 7 (el del Paso 5 en cada posición): **cumple**. Ocluidos: sub-rayos cuyo punto medido cae sobre otro objeto antes de la superficie horizontal esperada (siluetas); no entran en la estimación. Imposibles: Δz/d > 1 sin oclusión (p. ej. un signo invertido).

| Servo | Puntos | Error medio | P95 | % ≤ umbral |
|---|---|---|---|---|
| asentado | 140640 | 0.0207 m | 0.0484 m | 98.7 % |
| en movimiento | 1410 | 0.0179 m | 0.0451 m | 99.6 % |

## Python (`esperado`) vs Gazebo

| Métrica | Python | Gazebo | Diferencia abs. | Criterio | ¿Cumple? |
|---|---|---|---|---|---|
| cobertura volumétrica [fracción] | — | 0.984 | — | referencia (Python sin cabeceo) | — |
| cobertura zona cercana (r ≤ 2 m, z ≤ 0.5 m) | — | 0.934 | — | referencia (Python sin cabeceo) | — |

## Error de mapa (distancia punto-superficie)

| Media | RMSE | P95 | Máx. | % ≤ 10 cm |
|---|---|---|---|---|
| 0.0207 m | 0.0329 m | 0.0484 m | 0.621 m | 98.8 % |

## Esferas de prueba (10 cm)

| Objeto | Puntos a ≤ 10 cm | ¿Detectado? |
|---|---|---|
| objetivo_h010 | 0 | **no** |
| objetivo_h050 | 0 | **no** |
| objetivo_h100 | 0 | **no** |
| objetivo_h150 | 0 | **no** |
