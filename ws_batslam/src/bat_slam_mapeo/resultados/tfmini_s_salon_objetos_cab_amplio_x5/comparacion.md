# TFmini-S en `salon_objetos`

Datos: `/home/carlo/Bat_SLAM/ws_batslam/src/bat_slam_mapeo/resultados/tfmini_s_salon_objetos_cab_amplio_x5` (3 vueltas, 426150 puntos, 0 mediciones sin retorno). Reducción: **media_ponderada**, σ = 0.03 m.

## Mapeo 3D

25 posiciones del servo: una imagen 3D tarda 18.94 s en el dispositivo real (56.8 s en total), 142050 puntos por imagen, 1987 puntos/m² de superficie.

Completitud: fracción del área de las superficies reales de la sala (212 m², muestreadas cada 2.5 cm) con algún punto a ≤ d.

| d | Total | Piso, techo y paredes | Objetos |
|---|---|---|---|
| 2cm | 49.5 % | 50.8 % | 24.1 % |
| 5cm | 92.3 % | 93.8 % | 61.5 % |
| 10cm | 95.9 % | 96.6 % | 81.4 % |

Completitud a 5 cm por objeto: mesa_1 75 %, mesa_2 73 %, mesa_3 30 %, objetivo_h010 16 %, objetivo_h050 0 %, objetivo_h100 0 %, objetivo_h150 0 %, pared_xn 93 %, pared_xp 99 %, pared_yn 95 %, pared_yp 93 %, piso 87 %, poste 40 %, silla_1 69 %, silla_2 69 %, silla_3 93 %, techo 99 %

## Cabeceo (Paso 7): variante `amplio_x5`

Posiciones (elevación): -63.34°, -62.92°, -62.50°, -62.08°, -61.66°, -31.67°, -31.25°, -30.83°, -30.41°, -29.99°, +0.00°, +0.42°, +0.84°, +1.26°, +1.68°, +31.67°, +32.09°, +32.51°, +32.93°, +33.35°, +63.34°, +63.76°, +64.18°, +64.60°, +65.02°; orden zigzag; servo a 800 °/s (supuesto). Una imagen 3D = 25 vueltas = 18.94 s en el dispositivo real.

Mediciones con el servo en movimiento: 1.0 % (≈ 3.6° de azimut por vuelta, en promedio). Se colocan con el ángulo leído de la articulación, pero se excluyen de la prueba de elevación.

| Posición | Elevación ordenada | Mediciones asentadas | Sensores verificados | Error máx. [°] | Imposibles | Ocluidos | ±0.1° |
|---|---|---|---|---|---|---|---|
| 0 | -63.34° | 17010 | 15/15 | 0.0238 | 0 | 5 | sí |
| 1 | -62.92° | 16965 | 15/15 | 0.0237 | 0 | 7 | sí |
| 2 | -62.50° | 17010 | 15/15 | 0.0237 | 0 | 6 | sí |
| 3 | -62.08° | 17040 | 15/15 | 0.0235 | 0 | 8 | sí |
| 4 | -61.66° | 16725 | 15/15 | 0.0236 | 0 | 3 | sí |
| 5 | -31.67° | 16470 | 12/15 | 0.0391 | 0 | 10 | sí |
| 6 | -31.25° | 16980 | 12/15 | 0.0391 | 0 | 6 | sí |
| 7 | -30.83° | 16995 | 12/15 | 0.0260 | 0 | 8 | sí |
| 8 | -30.41° | 17040 | 11/15 | 0.0390 | 0 | 14 | sí |
| 9 | -29.99° | 16755 | 10/15 | 0.0389 | 0 | 15 | sí |
| 10 | +0.00° | 16470 | 7/15 | 0.0264 | 0 | 0 | sí |
| 11 | +0.42° | 16995 | 7/15 | 0.0266 | 0 | 1 | sí |
| 12 | +0.84° | 17025 | 7/15 | 0.0262 | 0 | 0 | sí |
| 13 | +1.26° | 17040 | 7/15 | 0.0266 | 0 | 0 | sí |
| 14 | +1.68° | 16740 | 7/15 | 0.0267 | 0 | 0 | sí |
| 15 | +31.67° | 16440 | 15/15 | 0.0287 | 0 | 0 | sí |
| 16 | +32.09° | 17010 | 15/15 | 0.0291 | 0 | 0 | sí |
| 17 | +32.51° | 17025 | 15/15 | 0.0303 | 0 | 0 | sí |
| 18 | +32.93° | 17025 | 15/15 | 0.0298 | 0 | 0 | sí |
| 19 | +33.35° | 16755 | 15/15 | 0.0297 | 0 | 0 | sí |
| 20 | +63.34° | 16425 | 15/15 | 0.0727 | 0 | 0 | sí |
| 21 | +63.76° | 17010 | 15/15 | 0.0344 | 0 | 0 | sí |
| 22 | +64.18° | 16950 | 15/15 | 0.0420 | 0 | 0 | sí |
| 23 | +64.60° | 17025 | 15/15 | 0.0402 | 0 | 0 | sí |
| 24 | +65.02° | 17010 | 15/15 | 0.1012 | 0 | 0 | **no** |

Criterio del Paso 7 (el del Paso 5 en cada posición): **NO cumple**. Ocluidos: sub-rayos cuyo punto medido cae sobre otro objeto antes de la superficie horizontal esperada (siluetas); no entran en la estimación. Imposibles: Δz/d > 1 sin oclusión (p. ej. un signo invertido).

| Servo | Puntos | Error medio | P95 | % ≤ umbral |
|---|---|---|---|---|
| asentado | 421935 | 0.0208 m | 0.0484 m | 98.8 % |
| en movimiento | 4215 | 0.0182 m | 0.0453 m | 99.6 % |

## Error de mapa (distancia punto-superficie)

| Media | RMSE | P95 | Máx. | % ≤ 10 cm |
|---|---|---|---|---|
| 0.0207 m | 0.0331 m | 0.0484 m | 0.624 m | 98.8 % |

## Esferas de prueba (10 cm)

| Objeto | Puntos a ≤ 10 cm | ¿Detectado? |
|---|---|---|
| objetivo_h010 | 0 | **no** |
| objetivo_h050 | 0 | **no** |
| objetivo_h100 | 0 | **no** |
| objetivo_h150 | 0 | **no** |
