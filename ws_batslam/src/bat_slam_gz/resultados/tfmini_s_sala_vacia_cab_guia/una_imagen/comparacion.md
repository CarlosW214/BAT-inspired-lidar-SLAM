# TFmini-S en `sala_vacia`

Datos: `/home/carlo/Bat_SLAM/ws_batslam/src/bat_slam_gz/resultados/tfmini_s_sala_vacia_cab_guia` (1 vueltas, 17055 puntos, 0 mediciones sin retorno). Reducción: **media_ponderada**, σ = 0.03 m.

## Cabeceo (Paso 7): variante `guia`

Posiciones (elevación): +0.00°, +2.00°, +4.00°; orden zigzag; servo a 400 °/s (supuesto). Una imagen 3D = 3 vueltas = 2.27 s en el dispositivo real.

Mediciones con el servo en movimiento: 0.5 % (≈ 1.9° de azimut por vuelta, en promedio). Se colocan con el ángulo leído de la articulación, pero se excluyen de la prueba de elevación.

| Posición | Elevación ordenada | Mediciones asentadas | Sensores verificados | Error máx. [°] | Imposibles | Ocluidos | ±0.1° |
|---|---|---|---|---|---|---|---|
| 0 | +0.00° | 5685 | 9/15 | 0.0376 | 0 | 0 | sí |
| 1 | +2.00° | 5640 | 9/15 | 0.0257 | 0 | 0 | sí |
| 2 | +4.00° | 5640 | 10/15 | 0.0258 | 0 | 0 | sí |

Criterio del Paso 7 (el del Paso 5 en cada posición): **cumple**. Ocluidos: sub-rayos cuyo punto medido cae sobre otro objeto antes de la superficie horizontal esperada (siluetas); no entran en la estimación. Imposibles: Δz/d > 1 sin oclusión (p. ej. un signo invertido).

| Servo | Puntos | Error medio | P95 | % ≤ umbral |
|---|---|---|---|---|
| asentado | 16965 | 0.0179 m | 0.0476 m | 99.6 % |
| en movimiento | 90 | 0.0198 m | 0.0526 m | 98.9 % |

## Python (`esperado`) vs Gazebo

| Métrica | Python | Gazebo | Diferencia abs. | Criterio | ¿Cumple? |
|---|---|---|---|---|---|
| cobertura volumétrica [fracción] | 0.794 | 0.872 | 0.078 | referencia (Python sin cabeceo) | — |
| cobertura zona cercana (r ≤ 2 m, z ≤ 0.5 m) | 0.741 | 0.997 | 0.256 | referencia (Python sin cabeceo) | — |
| piso visible desde [m] (huella del haz, desde la cara del sensor) | 1.486 | 1.471 | 0.015 | referencia (Python sin cabeceo) | — |
| techo visible desde [m] (huella del haz, desde la cara del sensor) | 4.677 | 3.995 | 0.682 | referencia (Python sin cabeceo) | — |

### Piso / techo visibles desde (todas las variantes)

| Superficie | sub-rayos, desde la cara del sensor | sub-rayos, desde el eje | puntos reducidos, desde el sensor | puntos reducidos, desde el eje |
|---|---|---|---|---|
| piso | 1.471 | 1.501 | 1.974 | 2.004 |
| techo | 3.995 | 4.015 | 4.131 | 4.151 |

## Error de mapa (distancia punto-superficie)

| Media | RMSE | P95 | Máx. | % ≤ 10 cm |
|---|---|---|---|---|
| 0.0179 m | 0.0246 m | 0.0476 m | 0.185 m | 99.6 % |

## Elevación de cada sensor (impactos en superficies horizontales)

| Sensor | θ YAML [°] | θ medido [°] | Error [°] | sub-rayos | imposibles | ocluidos | ±0.1° |
|---|---|---|---|---|---|---|---|
| s00 | -0.810 | -0.8476 | -0.0376 | 2006 | 0 | 0 | sí |
| s01 | 1.230 | — | — | 0 | 0 | 0 | — |
| s02 | 3.340 | — | — | 0 | 0 | 0 | — |
| s03 | 5.450 | — | — | 0 | 0 | 0 | — |
| s04 | 7.570 | — | — | 0 | 0 | 0 | — |
| s05 | 9.660 | 9.6844 | 0.0244 | 47 | 0 | 0 | sí |
| s06 | 11.760 | 11.7843 | 0.0243 | 671 | 0 | 0 | sí |
| s07 | 13.870 | 13.8941 | 0.0241 | 2429 | 0 | 0 | sí |
| s08 | 15.950 | 15.9251 | -0.0249 | 5721 | 0 | 0 | sí |
| s09 | 18.040 | 18.0148 | -0.0252 | 8565 | 0 | 0 | sí |
| s10 | 20.130 | 20.1046 | -0.0254 | 10013 | 0 | 0 | sí |
| s11 | 22.240 | 22.2146 | -0.0254 | 10004 | 0 | 0 | sí |
| s12 | 24.350 | 24.3247 | -0.0253 | 9805 | 0 | 0 | sí |
| s13 | 26.460 | 26.4345 | -0.0255 | 9998 | 0 | 0 | sí |
| s14 | 28.560 | 28.5345 | -0.0255 | 9868 | 0 | 0 | sí |

Residuo de distancia por sub-rayo (medida − esperada por trazado sobre el SDF del mundo): n = 150000, media = -0.0001 m, mediana |·| = 0.0050 m, P95 |·| = 0.0181 m, máx |·| = 0.2269 m.
