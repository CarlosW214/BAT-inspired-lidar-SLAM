# TF-Nova en `sala_vacia`

Datos: `/home/carlo/Bat_SLAM/ws_batslam/src/bat_slam_gz/resultados/tf_nova_sala_vacia_cab_amplio` (1 vueltas, 17190 puntos, 0 mediciones sin retorno). Reducción: **media_ponderada**, σ = 0.025 m.

## Cabeceo (Paso 7): variante `amplio`

Posiciones (elevación): -26.78°, +0.00°, +26.78°; orden zigzag; servo a 400 °/s (supuesto). Una imagen 3D = 3 vueltas = 1.26 s en el dispositivo real.

Mediciones con el servo en movimiento: 10.6 % (≈ 38.3° de azimut por vuelta, en promedio). Se colocan con el ángulo leído de la articulación, pero se excluyen de la prueba de elevación.

| Posición | Elevación ordenada | Mediciones asentadas | Sensores verificados | Error máx. [°] | Imposibles | Ocluidos | ±0.1° |
|---|---|---|---|---|---|---|---|
| 0 | -26.78° | 5730 | 15/15 | 0.0448 | 0 | 0 | sí |
| 1 | +0.00° | 4815 | 8/15 | 0.0047 | 0 | 1 | sí |
| 2 | +26.78° | 4815 | 15/15 | 0.0038 | 0 | 0 | sí |

Criterio del Paso 7 (el del Paso 5 en cada posición): **cumple**. Ocluidos: sub-rayos cuyo punto medido cae sobre otro objeto antes de la superficie horizontal esperada (siluetas); no entran en la estimación. Imposibles: Δz/d > 1 sin oclusión (p. ej. un signo invertido).

| Servo | Puntos | Error medio | P95 | % ≤ umbral |
|---|---|---|---|---|
| asentado | 15360 | 0.0150 m | 0.0395 m | 98.8 % |
| en movimiento | 1830 | 0.0224 m | 0.0603 m | 96.5 % |

## Python (`esperado`) vs Gazebo

| Métrica | Python | Gazebo | Diferencia abs. | Criterio | ¿Cumple? |
|---|---|---|---|---|---|
| cobertura volumétrica [fracción] | 0.344 | 0.814 | 0.470 | referencia (Python sin cabeceo) | — |
| cobertura zona cercana (r ≤ 2 m, z ≤ 0.5 m) | 0.333 | 0.999 | 0.666 | referencia (Python sin cabeceo) | — |
| piso visible desde [m] (huella del haz, desde la cara del sensor) | 0.973 | 0.095 | 0.878 | referencia (Python sin cabeceo) | — |
| techo visible desde [m] (huella del haz, desde la cara del sensor) | 5.920 | 2.151 | 3.769 | referencia (Python sin cabeceo) | — |

### Piso / techo visibles desde (todas las variantes)

| Superficie | sub-rayos, desde la cara del sensor | sub-rayos, desde el eje | puntos reducidos, desde el sensor | puntos reducidos, desde el eje |
|---|---|---|---|---|
| piso | 0.095 | 0.046 | 0.046 | 0.000 |
| techo | 2.151 | 2.102 | 2.164 | 2.116 |

## Error de mapa (distancia punto-superficie)

| Media | RMSE | P95 | Máx. | % ≤ 10 cm |
|---|---|---|---|---|
| 0.0158 m | 0.0372 m | 0.0410 m | 0.472 m | 98.5 % |

## Elevación de cada sensor (impactos en superficies horizontales)

| Sensor | θ YAML [°] | θ medido [°] | Error [°] | sub-rayos | imposibles | ocluidos | ±0.1° |
|---|---|---|---|---|---|---|---|
| s00 | -2.460 | -2.4546 | 0.0054 | 10047 | 0 | 0 | sí |
| s01 | -0.540 | -0.5370 | 0.0030 | 8401 | 0 | 0 | sí |
| s02 | 1.190 | 1.2108 | 0.0208 | 6881 | 0 | 0 | sí |
| s03 | 3.080 | 3.0921 | 0.0121 | 6792 | 0 | 0 | sí |
| s04 | 4.980 | 4.9876 | 0.0076 | 6857 | 0 | 0 | sí |
| s05 | 6.930 | 6.9360 | 0.0060 | 6965 | 0 | 0 | sí |
| s06 | 8.880 | 8.8860 | 0.0060 | 6815 | 0 | 0 | sí |
| s07 | 10.810 | 10.8141 | 0.0041 | 6800 | 0 | 0 | sí |
| s08 | 12.740 | 12.7434 | 0.0034 | 6997 | 0 | 0 | sí |
| s09 | 14.690 | 14.6931 | 0.0031 | 7195 | 0 | 1 | sí |
| s10 | 16.610 | 16.6126 | 0.0026 | 7918 | 0 | 0 | sí |
| s11 | 18.540 | 18.5420 | 0.0020 | 9552 | 0 | 0 | sí |
| s12 | 20.150 | 20.1516 | 0.0016 | 9878 | 0 | 0 | sí |
| s13 | 21.730 | 21.7313 | 0.0013 | 10014 | 0 | 0 | sí |
| s14 | 23.320 | 23.3215 | 0.0015 | 9922 | 0 | 0 | sí |

Residuo de distancia por sub-rayo (medida − esperada por trazado sobre el SDF del mundo): n = 150000, media = 0.0002 m, mediana |·| = 0.0004 m, P95 |·| = 0.0050 m, máx |·| = 0.0117 m.
