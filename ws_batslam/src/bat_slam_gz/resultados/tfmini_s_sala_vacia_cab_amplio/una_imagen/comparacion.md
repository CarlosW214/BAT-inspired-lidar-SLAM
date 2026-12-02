# TFmini-S en `sala_vacia`

Datos: `/home/carlo/Bat_SLAM/ws_batslam/src/bat_slam_gz/resultados/tfmini_s_sala_vacia_cab_amplio` (1 vueltas, 17055 puntos, 0 mediciones sin retorno). Reducción: **media_ponderada**, σ = 0.03 m.

## Cabeceo (Paso 7): variante `amplio`

Posiciones (elevación): -31.67°, +0.00°, +31.67°; orden zigzag; servo a 400 °/s (supuesto). Una imagen 3D = 3 vueltas = 2.27 s en el dispositivo real.

Mediciones con el servo en movimiento: 7.0 % (≈ 25.3° de azimut por vuelta, en promedio). Se colocan con el ángulo leído de la articulación, pero se excluyen de la prueba de elevación.

| Posición | Elevación ordenada | Mediciones asentadas | Sensores verificados | Error máx. [°] | Imposibles | Ocluidos | ±0.1° |
|---|---|---|---|---|---|---|---|
| 0 | -31.67° | 5685 | 15/15 | 0.0350 | 0 | 0 | sí |
| 1 | +0.00° | 5085 | 9/15 | 0.0376 | 0 | 0 | sí |
| 2 | +31.67° | 5085 | 15/15 | 0.0267 | 0 | 0 | sí |

Criterio del Paso 7 (el del Paso 5 en cada posición): **cumple**. Ocluidos: sub-rayos cuyo punto medido cae sobre otro objeto antes de la superficie horizontal esperada (siluetas); no entran en la estimación. Imposibles: Δz/d > 1 sin oclusión (p. ej. un signo invertido).

| Servo | Puntos | Error medio | P95 | % ≤ umbral |
|---|---|---|---|---|
| asentado | 15855 | 0.0145 m | 0.0400 m | 99.9 % |
| en movimiento | 1200 | 0.0162 m | 0.0487 m | 99.2 % |

## Python (`esperado`) vs Gazebo

| Métrica | Python | Gazebo | Diferencia abs. | Criterio | ¿Cumple? |
|---|---|---|---|---|---|
| cobertura volumétrica [fracción] | 0.794 | 0.971 | 0.176 | referencia (Python sin cabeceo) | — |
| cobertura zona cercana (r ≤ 2 m, z ≤ 0.5 m) | 0.741 | 0.999 | 0.258 | referencia (Python sin cabeceo) | — |
| piso visible desde [m] (huella del haz, desde la cara del sensor) | 1.486 | 0.084 | 1.402 | referencia (Python sin cabeceo) | — |
| techo visible desde [m] (huella del haz, desde la cara del sensor) | 4.677 | 1.459 | 3.218 | referencia (Python sin cabeceo) | — |

### Piso / techo visibles desde (todas las variantes)

| Superficie | sub-rayos, desde la cara del sensor | sub-rayos, desde el eje | puntos reducidos, desde el sensor | puntos reducidos, desde el eje |
|---|---|---|---|---|
| piso | 0.084 | 0.036 | 0.041 | 0.000 |
| techo | 1.459 | 1.411 | 1.513 | 1.465 |

## Error de mapa (distancia punto-superficie)

| Media | RMSE | P95 | Máx. | % ≤ 10 cm |
|---|---|---|---|---|
| 0.0147 m | 0.0202 m | 0.0407 m | 0.185 m | 99.8 % |

## Elevación de cada sensor (impactos en superficies horizontales)

| Sensor | θ YAML [°] | θ medido [°] | Error [°] | sub-rayos | imposibles | ocluidos | ±0.1° |
|---|---|---|---|---|---|---|---|
| s00 | -0.810 | -0.8301 | -0.0201 | 8726 | 0 | 0 | sí |
| s01 | 1.230 | 1.2492 | 0.0192 | 6816 | 0 | 0 | sí |
| s02 | 3.340 | 3.3336 | -0.0064 | 6838 | 0 | 0 | sí |
| s03 | 5.450 | 5.4432 | -0.0068 | 6835 | 0 | 0 | sí |
| s04 | 7.570 | 7.5645 | -0.0055 | 6769 | 0 | 0 | sí |
| s05 | 9.660 | 9.6485 | -0.0115 | 6824 | 0 | 0 | sí |
| s06 | 11.760 | 11.7349 | -0.0251 | 6767 | 0 | 0 | sí |
| s07 | 13.870 | 13.8526 | -0.0174 | 6933 | 0 | 0 | sí |
| s08 | 15.950 | 15.9316 | -0.0184 | 7578 | 0 | 0 | sí |
| s09 | 18.040 | 18.0222 | -0.0178 | 8699 | 0 | 0 | sí |
| s10 | 20.130 | 20.1048 | -0.0252 | 9875 | 0 | 0 | sí |
| s11 | 22.240 | 22.2156 | -0.0244 | 10123 | 0 | 0 | sí |
| s12 | 24.350 | 24.3251 | -0.0249 | 10003 | 0 | 0 | sí |
| s13 | 26.460 | 26.4350 | -0.0250 | 10058 | 0 | 0 | sí |
| s14 | 28.560 | 28.5347 | -0.0253 | 9586 | 0 | 0 | sí |

Residuo de distancia por sub-rayo (medida − esperada por trazado sobre el SDF del mundo): n = 150000, media = -0.0006 m, mediana |·| = 0.0023 m, P95 |·| = 0.0216 m, máx |·| = 0.2270 m.
