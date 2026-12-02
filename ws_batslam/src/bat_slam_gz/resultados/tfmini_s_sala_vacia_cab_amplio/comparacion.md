# TFmini-S en `sala_vacia`

Datos: `/home/carlo/Bat_SLAM/ws_batslam/src/bat_slam_gz/resultados/tfmini_s_sala_vacia_cab_amplio` (3 vueltas, 51150 puntos, 0 mediciones sin retorno). Reducción: **media_ponderada**, σ = 0.03 m.

## Cabeceo (Paso 7): variante `amplio`

Posiciones (elevación): -31.67°, +0.00°, +31.67°; orden zigzag; servo a 400 °/s (supuesto). Una imagen 3D = 3 vueltas = 2.27 s en el dispositivo real.

Mediciones con el servo en movimiento: 7.0 % (≈ 25.3° de azimut por vuelta, en promedio). Se colocan con el ángulo leído de la articulación, pero se excluyen de la prueba de elevación.

| Posición | Elevación ordenada | Mediciones asentadas | Sensores verificados | Error máx. [°] | Imposibles | Ocluidos | ±0.1° |
|---|---|---|---|---|---|---|---|
| 0 | -31.67° | 16455 | 15/15 | 0.0350 | 0 | 0 | sí |
| 1 | +0.00° | 15240 | 9/15 | 0.0376 | 0 | 0 | sí |
| 2 | +31.67° | 15855 | 15/15 | 0.0267 | 0 | 0 | sí |

Criterio del Paso 7 (el del Paso 5 en cada posición): **cumple**. Ocluidos: sub-rayos cuyo punto medido cae sobre otro objeto antes de la superficie horizontal esperada (siluetas); no entran en la estimación. Imposibles: Δz/d > 1 sin oclusión (p. ej. un signo invertido).

| Servo | Puntos | Error medio | P95 | % ≤ umbral |
|---|---|---|---|---|
| asentado | 47550 | 0.0147 m | 0.0402 m | 99.9 % |
| en movimiento | 3600 | 0.0164 m | 0.0475 m | 99.1 % |

## Python (`esperado`) vs Gazebo

| Métrica | Python | Gazebo | Diferencia abs. | Criterio | ¿Cumple? |
|---|---|---|---|---|---|
| cobertura volumétrica [fracción] | 0.794 | 0.978 | 0.183 | referencia (Python sin cabeceo) | — |
| cobertura zona cercana (r ≤ 2 m, z ≤ 0.5 m) | 0.741 | 0.999 | 0.258 | referencia (Python sin cabeceo) | — |
| piso visible desde [m] (huella del haz, desde la cara del sensor) | 1.486 | 0.084 | 1.402 | referencia (Python sin cabeceo) | — |
| techo visible desde [m] (huella del haz, desde la cara del sensor) | 4.677 | 1.459 | 3.218 | referencia (Python sin cabeceo) | — |

### Piso / techo visibles desde (todas las variantes)

| Superficie | sub-rayos, desde la cara del sensor | sub-rayos, desde el eje | puntos reducidos, desde el sensor | puntos reducidos, desde el eje |
|---|---|---|---|---|
| piso | 0.084 | 0.036 | 0.041 | 0.000 |
| techo | 1.459 | 1.411 | 1.512 | 1.464 |

## Error de mapa (distancia punto-superficie)

| Media | RMSE | P95 | Máx. | % ≤ 10 cm |
|---|---|---|---|---|
| 0.0148 m | 0.0203 m | 0.0408 m | 0.185 m | 99.8 % |

## Elevación de cada sensor (impactos en superficies horizontales)

| Sensor | θ YAML [°] | θ medido [°] | Error [°] | sub-rayos | imposibles | ocluidos | ±0.1° |
|---|---|---|---|---|---|---|---|
| s00 | -0.810 | -0.8302 | -0.0202 | 8724 | 0 | 0 | sí |
| s01 | 1.230 | 1.2144 | -0.0156 | 6831 | 0 | 0 | sí |
| s02 | 3.340 | 3.3336 | -0.0064 | 6880 | 0 | 0 | sí |
| s03 | 5.450 | 5.4432 | -0.0068 | 6883 | 0 | 0 | sí |
| s04 | 7.570 | 7.5644 | -0.0056 | 6876 | 0 | 0 | sí |
| s05 | 9.660 | 9.6484 | -0.0116 | 6806 | 0 | 0 | sí |
| s06 | 11.760 | 11.7463 | -0.0137 | 6799 | 0 | 0 | sí |
| s07 | 13.870 | 13.8527 | -0.0173 | 6944 | 0 | 0 | sí |
| s08 | 15.950 | 15.9315 | -0.0185 | 7447 | 0 | 0 | sí |
| s09 | 18.040 | 18.0222 | -0.0178 | 8777 | 0 | 0 | sí |
| s10 | 20.130 | 20.1049 | -0.0251 | 9814 | 0 | 0 | sí |
| s11 | 22.240 | 22.2152 | -0.0248 | 9934 | 0 | 0 | sí |
| s12 | 24.350 | 24.3251 | -0.0249 | 10029 | 0 | 0 | sí |
| s13 | 26.460 | 26.4349 | -0.0251 | 9885 | 0 | 0 | sí |
| s14 | 28.560 | 28.5347 | -0.0253 | 9615 | 0 | 0 | sí |

Residuo de distancia por sub-rayo (medida − esperada por trazado sobre el SDF del mundo): n = 150000, media = -0.0006 m, mediana |·| = 0.0023 m, P95 |·| = 0.0215 m, máx |·| = 0.2270 m.
