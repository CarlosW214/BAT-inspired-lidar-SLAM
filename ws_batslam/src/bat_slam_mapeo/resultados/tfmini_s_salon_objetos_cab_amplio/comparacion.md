# TFmini-S en `salon_objetos`

Datos: `/home/carlo/Bat_SLAM/ws_batslam/src/bat_slam_mapeo/resultados/tfmini_s_salon_objetos_cab_amplio` (3 vueltas, 85230 puntos, 0 mediciones sin retorno). Reducción: **media_ponderada**, σ = 0.03 m.

## Mapeo 3D

5 posiciones del servo: una imagen 3D tarda 3.79 s en el dispositivo real (11.4 s en total), 28410 puntos por imagen, 397 puntos/m² de superficie.

Completitud: fracción del área de las superficies reales de la sala (212 m², muestreadas cada 2.5 cm) con algún punto a ≤ d.

| d | Total | Piso, techo y paredes | Objetos |
|---|---|---|---|
| 2cm | 12.7 % | 12.9 % | 7.8 % |
| 5cm | 50.9 % | 51.9 % | 29.4 % |
| 10cm | 83.5 % | 85.0 % | 53.5 % |

Completitud a 5 cm por objeto: mesa_1 21 %, mesa_2 22 %, mesa_3 9 %, objetivo_h010 0 %, objetivo_h050 0 %, objetivo_h100 0 %, objetivo_h150 0 %, pared_xn 47 %, pared_xp 49 %, pared_yn 50 %, pared_yp 54 %, piso 50 %, poste 13 %, silla_1 52 %, silla_2 53 %, silla_3 90 %, techo 57 %

## Cabeceo (Paso 7): variante `amplio`

Posiciones (elevación): -63.34°, -31.67°, +0.00°, +31.67°, +63.34°; orden zigzag; servo a 800 °/s (supuesto). Una imagen 3D = 5 vueltas = 3.79 s en el dispositivo real.

Mediciones con el servo en movimiento: 4.2 % (≈ 15.1° de azimut por vuelta, en promedio). Se colocan con el ángulo leído de la articulación, pero se excluyen de la prueba de elevación.

| Posición | Elevación ordenada | Mediciones asentadas | Sensores verificados | Error máx. [°] | Imposibles | Ocluidos | ±0.1° |
|---|---|---|---|---|---|---|---|
| 0 | -63.34° | 16755 | 15/15 | 0.0236 | 0 | 6 | sí |
| 1 | -31.67° | 16155 | 12/15 | 0.0391 | 0 | 12 | sí |
| 2 | +0.00° | 16155 | 7/15 | 0.0263 | 0 | 0 | sí |
| 3 | +31.67° | 16155 | 15/15 | 0.0289 | 0 | 0 | sí |
| 4 | +63.34° | 16440 | 15/15 | 0.0707 | 0 | 0 | sí |

Criterio del Paso 7 (el del Paso 5 en cada posición): **cumple**. Ocluidos: sub-rayos cuyo punto medido cae sobre otro objeto antes de la superficie horizontal esperada (siluetas); no entran en la estimación. Imposibles: Δz/d > 1 sin oclusión (p. ej. un signo invertido).

| Servo | Puntos | Error medio | P95 | % ≤ umbral |
|---|---|---|---|---|
| asentado | 81660 | 0.0211 m | 0.0486 m | 98.6 % |
| en movimiento | 3570 | 0.0174 m | 0.0443 m | 99.8 % |

## Error de mapa (distancia punto-superficie)

| Media | RMSE | P95 | Máx. | % ≤ 10 cm |
|---|---|---|---|---|
| 0.0209 m | 0.0347 m | 0.0484 m | 0.621 m | 98.6 % |

## Esferas de prueba (10 cm)

| Objeto | Puntos a ≤ 10 cm | ¿Detectado? |
|---|---|---|
| objetivo_h010 | 0 | **no** |
| objetivo_h050 | 0 | **no** |
| objetivo_h100 | 0 | **no** |
| objetivo_h150 | 0 | **no** |
