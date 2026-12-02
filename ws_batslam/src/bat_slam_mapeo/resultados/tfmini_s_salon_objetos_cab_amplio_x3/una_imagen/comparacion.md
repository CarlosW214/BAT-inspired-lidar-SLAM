# TFmini-S en `salon_objetos`

Datos: `/home/carlo/Bat_SLAM/ws_batslam/src/bat_slam_mapeo/resultados/tfmini_s_salon_objetos_cab_amplio_x3` (1 vueltas, 85230 puntos, 0 mediciones sin retorno). Reducción: **media_ponderada**, σ = 0.03 m.

## Mapeo 3D

15 posiciones del servo: una imagen 3D tarda 11.36 s en el dispositivo real (11.4 s en total), 85230 puntos por imagen, 397 puntos/m² de superficie.

Completitud: fracción del área de las superficies reales de la sala (212 m², muestreadas cada 2.5 cm) con algún punto a ≤ d.

| d | Total | Piso, techo y paredes | Objetos |
|---|---|---|---|
| 2cm | 17.3 % | 17.7 % | 10.0 % |
| 5cm | 76.6 % | 78.3 % | 41.7 % |
| 10cm | 94.7 % | 95.8 % | 71.1 % |

Completitud a 5 cm por objeto: mesa_1 46 %, mesa_2 45 %, mesa_3 15 %, objetivo_h010 0 %, objetivo_h050 0 %, objetivo_h100 0 %, objetivo_h150 0 %, pared_xn 79 %, pared_xp 84 %, pared_yn 82 %, pared_yp 79 %, piso 69 %, poste 13 %, silla_1 59 %, silla_2 58 %, silla_3 90 %, techo 83 %

## Cabeceo (Paso 7): variante `amplio_x3`

Posiciones (elevación): -63.34°, -62.64°, -61.94°, -31.67°, -30.97°, -30.27°, +0.00°, +0.70°, +1.40°, +31.67°, +32.37°, +33.07°, +63.34°, +64.04°, +64.74°; orden zigzag; servo a 800 °/s (supuesto). Una imagen 3D = 15 vueltas = 11.36 s en el dispositivo real.

Mediciones con el servo en movimiento: 1.5 % (≈ 5.3° de azimut por vuelta, en promedio). Se colocan con el ángulo leído de la articulación, pero se excluyen de la prueba de elevación.

| Posición | Elevación ordenada | Mediciones asentadas | Sensores verificados | Error máx. [°] | Imposibles | Ocluidos | ±0.1° |
|---|---|---|---|---|---|---|---|
| 0 | -63.34° | 5685 | 15/15 | 0.0236 | 0 | 3 | sí |
| 1 | -62.64° | 5670 | 15/15 | 0.0237 | 0 | 10 | sí |
| 2 | -61.94° | 5670 | 15/15 | 0.0236 | 0 | 1 | sí |
| 3 | -31.67° | 5400 | 12/15 | 0.0392 | 0 | 16 | sí |
| 4 | -30.97° | 5670 | 12/15 | 0.0262 | 0 | 3 | sí |
| 5 | -30.27° | 5670 | 10/15 | 0.0238 | 0 | 1 | sí |
| 6 | +0.00° | 5400 | 7/15 | 0.0264 | 0 | 0 | sí |
| 7 | +0.70° | 5670 | 7/15 | 0.0264 | 0 | 0 | sí |
| 8 | +1.40° | 5670 | 7/15 | 0.0264 | 0 | 1 | sí |
| 9 | +31.67° | 5385 | 15/15 | 0.0289 | 0 | 0 | sí |
| 10 | +32.37° | 5670 | 15/15 | 0.0302 | 0 | 0 | sí |
| 11 | +33.07° | 5670 | 15/15 | 0.0293 | 0 | 0 | sí |
| 12 | +63.34° | 5400 | 15/15 | 0.0688 | 0 | 0 | sí |
| 13 | +64.04° | 5685 | 15/15 | 0.0427 | 0 | 0 | sí |
| 14 | +64.74° | 5670 | 15/15 | 0.0396 | 0 | 0 | sí |

Criterio del Paso 7 (el del Paso 5 en cada posición): **cumple**. Ocluidos: sub-rayos cuyo punto medido cae sobre otro objeto antes de la superficie horizontal esperada (siluetas); no entran en la estimación. Imposibles: Δz/d > 1 sin oclusión (p. ej. un signo invertido).

| Servo | Puntos | Error medio | P95 | % ≤ umbral |
|---|---|---|---|---|
| asentado | 83985 | 0.0208 m | 0.0485 m | 98.7 % |
| en movimiento | 1245 | 0.0183 m | 0.0457 m | 99.5 % |

## Python (`esperado`) vs Gazebo

| Métrica | Python | Gazebo | Diferencia abs. | Criterio | ¿Cumple? |
|---|---|---|---|---|---|
| cobertura volumétrica [fracción] | — | 0.984 | — | referencia (Python sin cabeceo) | — |
| cobertura zona cercana (r ≤ 2 m, z ≤ 0.5 m) | — | 0.934 | — | referencia (Python sin cabeceo) | — |

## Error de mapa (distancia punto-superficie)

| Media | RMSE | P95 | Máx. | % ≤ 10 cm |
|---|---|---|---|---|
| 0.0207 m | 0.0333 m | 0.0485 m | 0.623 m | 98.7 % |

## Esferas de prueba (10 cm)

| Objeto | Puntos a ≤ 10 cm | ¿Detectado? |
|---|---|---|
| objetivo_h010 | 0 | **no** |
| objetivo_h050 | 0 | **no** |
| objetivo_h100 | 0 | **no** |
| objetivo_h150 | 0 | **no** |
