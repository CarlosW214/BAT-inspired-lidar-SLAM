# TFmini-S en `salon_objetos`

Datos: `/home/carlo/Bat_SLAM/ws_batslam/src/bat_slam_mapeo/resultados/tfmini_s_salon_objetos_cab_amplio_x3` (3 vueltas, 255690 puntos, 0 mediciones sin retorno). Reducción: **media_ponderada**, σ = 0.03 m.

## Mapeo 3D

15 posiciones del servo: una imagen 3D tarda 11.36 s en el dispositivo real (34.1 s en total), 85230 puntos por imagen, 1192 puntos/m² de superficie.

Completitud: fracción del área de las superficies reales de la sala (212 m², muestreadas cada 2.5 cm) con algún punto a ≤ d.

| d | Total | Piso, techo y paredes | Objetos |
|---|---|---|---|
| 2cm | 35.2 % | 36.0 % | 18.1 % |
| 5cm | 88.6 % | 90.3 % | 52.8 % |
| 10cm | 95.5 % | 96.4 % | 77.2 % |

Completitud a 5 cm por objeto: mesa_1 61 %, mesa_2 59 %, mesa_3 23 %, objetivo_h010 16 %, objetivo_h050 0 %, objetivo_h100 0 %, objetivo_h150 0 %, pared_xn 92 %, pared_xp 98 %, pared_yn 94 %, pared_yp 91 %, piso 81 %, poste 29 %, silla_1 67 %, silla_2 67 %, silla_3 93 %, techo 94 %

## Cabeceo (Paso 7): variante `amplio_x3`

Posiciones (elevación): -63.34°, -62.64°, -61.94°, -31.67°, -30.97°, -30.27°, +0.00°, +0.70°, +1.40°, +31.67°, +32.37°, +33.07°, +63.34°, +64.04°, +64.74°; orden zigzag; servo a 800 °/s (supuesto). Una imagen 3D = 15 vueltas = 11.36 s en el dispositivo real.

Mediciones con el servo en movimiento: 1.5 % (≈ 5.3° de azimut por vuelta, en promedio). Se colocan con el ángulo leído de la articulación, pero se excluyen de la prueba de elevación.

| Posición | Elevación ordenada | Mediciones asentadas | Sensores verificados | Error máx. [°] | Imposibles | Ocluidos | ±0.1° |
|---|---|---|---|---|---|---|---|
| 0 | -63.34° | 17025 | 15/15 | 0.0238 | 0 | 3 | sí |
| 1 | -62.64° | 17010 | 15/15 | 0.0237 | 0 | 10 | sí |
| 2 | -61.94° | 16740 | 15/15 | 0.0235 | 0 | 8 | sí |
| 3 | -31.67° | 16470 | 12/15 | 0.0392 | 0 | 11 | sí |
| 4 | -30.97° | 17010 | 12/15 | 0.0262 | 0 | 6 | sí |
| 5 | -30.27° | 16740 | 11/15 | 0.0311 | 0 | 4 | sí |
| 6 | +0.00° | 16470 | 7/15 | 0.0263 | 0 | 0 | sí |
| 7 | +0.70° | 17025 | 7/15 | 0.0263 | 0 | 0 | sí |
| 8 | +1.40° | 16740 | 7/15 | 0.0264 | 0 | 0 | sí |
| 9 | +31.67° | 16455 | 15/15 | 0.0288 | 0 | 0 | sí |
| 10 | +32.37° | 17010 | 15/15 | 0.0303 | 0 | 0 | sí |
| 11 | +33.07° | 16740 | 15/15 | 0.0293 | 0 | 0 | sí |
| 12 | +63.34° | 16470 | 15/15 | 0.0727 | 0 | 0 | sí |
| 13 | +64.04° | 17025 | 15/15 | 0.0429 | 0 | 0 | sí |
| 14 | +64.74° | 17010 | 15/15 | 0.0396 | 0 | 0 | sí |

Criterio del Paso 7 (el del Paso 5 en cada posición): **cumple**. Ocluidos: sub-rayos cuyo punto medido cae sobre otro objeto antes de la superficie horizontal esperada (siluetas); no entran en la estimación. Imposibles: Δz/d > 1 sin oclusión (p. ej. un signo invertido).

| Servo | Puntos | Error medio | P95 | % ≤ umbral |
|---|---|---|---|---|
| asentado | 251940 | 0.0208 m | 0.0485 m | 98.7 % |
| en movimiento | 3750 | 0.0181 m | 0.0444 m | 99.6 % |

## Error de mapa (distancia punto-superficie)

| Media | RMSE | P95 | Máx. | % ≤ 10 cm |
|---|---|---|---|---|
| 0.0208 m | 0.0333 m | 0.0484 m | 0.628 m | 98.8 % |

## Esferas de prueba (10 cm)

| Objeto | Puntos a ≤ 10 cm | ¿Detectado? |
|---|---|---|
| objetivo_h010 | 1 | **no** |
| objetivo_h050 | 0 | **no** |
| objetivo_h100 | 0 | **no** |
| objetivo_h150 | 0 | **no** |
