# TF-Nova en `sala_vacia`

Datos: `/home/carlo/Bat_SLAM/ws_batslam/src/bat_slam_gz/resultados/tf_nova_sala_vacia_cab_guia` (1 vueltas, 17190 puntos, 0 mediciones sin retorno). Reducción: **media_ponderada**, σ = 0.025 m.

## Cabeceo (Paso 7): variante `guia`

Posiciones (elevación): +0.00°, +2.00°, +4.00°; orden zigzag; servo a 400 °/s (supuesto). Una imagen 3D = 3 vueltas = 1.26 s en el dispositivo real.

Mediciones con el servo en movimiento: 0.9 % (≈ 3.1° de azimut por vuelta, en promedio). Se colocan con el ángulo leído de la articulación, pero se excluyen de la prueba de elevación.

| Posición | Elevación ordenada | Mediciones asentadas | Sensores verificados | Error máx. [°] | Imposibles | Ocluidos | ±0.1° |
|---|---|---|---|---|---|---|---|
| 0 | +0.00° | 5730 | 8/15 | 0.0047 | 0 | 0 | sí |
| 1 | +2.00° | 5655 | 8/15 | 0.0021 | 0 | 0 | sí |
| 2 | +4.00° | 5655 | 8/15 | 0.0020 | 0 | 0 | sí |

Criterio del Paso 7 (el del Paso 5 en cada posición): **cumple**. Ocluidos: sub-rayos cuyo punto medido cae sobre otro objeto antes de la superficie horizontal esperada (siluetas); no entran en la estimación. Imposibles: Δz/d > 1 sin oclusión (p. ej. un signo invertido).

| Servo | Puntos | Error medio | P95 | % ≤ umbral |
|---|---|---|---|---|
| asentado | 17040 | 0.0287 m | 0.0850 m | 95.5 % |
| en movimiento | 150 | 0.0199 m | 0.0473 m | 100.0 % |

## Python (`esperado`) vs Gazebo

| Métrica | Python | Gazebo | Diferencia abs. | Criterio | ¿Cumple? |
|---|---|---|---|---|---|
| cobertura volumétrica [fracción] | 0.344 | 0.756 | 0.412 | referencia (Python sin cabeceo) | — |
| cobertura zona cercana (r ≤ 2 m, z ≤ 0.5 m) | 0.333 | 0.998 | 0.665 | referencia (Python sin cabeceo) | — |
| piso visible desde [m] (huella del haz, desde la cara del sensor) | 0.973 | 0.966 | 0.007 | referencia (Python sin cabeceo) | — |
| techo visible desde [m] (huella del haz, desde la cara del sensor) | 5.920 | 4.950 | 0.970 | referencia (Python sin cabeceo) | — |

### Piso / techo visibles desde (todas las variantes)

| Superficie | sub-rayos, desde la cara del sensor | sub-rayos, desde el eje | puntos reducidos, desde el sensor | puntos reducidos, desde el eje |
|---|---|---|---|---|
| piso | 0.966 | 0.996 | 1.050 | 1.080 |
| techo | 4.950 | 4.968 | 5.007 | 5.025 |

## Error de mapa (distancia punto-superficie)

| Media | RMSE | P95 | Máx. | % ≤ 10 cm |
|---|---|---|---|---|
| 0.0286 m | 0.0622 m | 0.0837 m | 0.491 m | 95.6 % |

## Elevación de cada sensor (impactos en superficies horizontales)

| Sensor | θ YAML [°] | θ medido [°] | Error [°] | sub-rayos | imposibles | ocluidos | ±0.1° |
|---|---|---|---|---|---|---|---|
| s00 | -2.460 | -2.4567 | 0.0033 | 4951 | 0 | 0 | sí |
| s01 | -0.540 | -0.5411 | -0.0011 | 1649 | 0 | 0 | sí |
| s02 | 1.190 | — | — | 0 | 0 | 0 | — |
| s03 | 3.080 | — | — | 0 | 0 | 0 | — |
| s04 | 4.980 | — | — | 0 | 0 | 0 | — |
| s05 | 6.930 | — | — | 0 | 0 | 0 | — |
| s06 | 8.880 | — | — | 0 | 0 | 0 | — |
| s07 | 10.810 | 10.8120 | 0.0020 | 304 | 0 | 0 | sí |
| s08 | 12.740 | 12.7415 | 0.0015 | 1533 | 0 | 0 | sí |
| s09 | 14.690 | 14.6915 | 0.0015 | 4157 | 0 | 0 | sí |
| s10 | 16.610 | 16.6113 | 0.0013 | 7212 | 0 | 0 | sí |
| s11 | 18.540 | 18.5413 | 0.0013 | 9461 | 0 | 0 | sí |
| s12 | 20.150 | 20.1513 | 0.0013 | 9974 | 0 | 0 | sí |
| s13 | 21.730 | 21.7314 | 0.0014 | 10077 | 0 | 0 | sí |
| s14 | 23.320 | 23.3215 | 0.0015 | 9904 | 0 | 0 | sí |

Residuo de distancia por sub-rayo (medida − esperada por trazado sobre el SDF del mundo): n = 150000, media = 0.0000 m, mediana |·| = 0.0013 m, P95 |·| = 0.0064 m, máx |·| = 0.0115 m.
