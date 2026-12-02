# TF-Nova en `prueba_pared`

Datos: `/home/carlo/Bat_SLAM/ws_batslam/src/bat_slam_gz/resultados/verificacion_2026-11-13/tf_nova_prueba_pared` (3 vueltas, 17190 puntos, 0 mediciones sin retorno). Reducción: **media_ponderada**, σ = 0.025 m.

## Error de mapa (distancia punto-superficie)

| Media | RMSE | P95 | Máx. | % ≤ 10 cm |
|---|---|---|---|---|
| 0.0184 m | 0.0231 m | 0.0448 m | 0.089 m | 100.0 % |

## Elevación de cada sensor (impactos en superficies horizontales)

| Sensor | θ YAML [°] | θ medido [°] | Error [°] | sub-rayos | imposibles | ocluidos | ±0.1° |
|---|---|---|---|---|---|---|---|
| s00 | -2.460 | -2.4553 | 0.0047 | 10027 | 0 | 0 | sí |
| s01 | -0.540 | — | — | 0 | 0 | 0 | — |
| s02 | 1.190 | — | — | 0 | 0 | 0 | — |
| s03 | 3.080 | — | — | 0 | 0 | 0 | — |
| s04 | 4.980 | — | — | 0 | 0 | 0 | — |
| s05 | 6.930 | — | — | 0 | 0 | 0 | — |
| s06 | 8.880 | — | — | 0 | 0 | 0 | — |
| s07 | 10.810 | — | — | 0 | 0 | 0 | — |
| s08 | 12.740 | — | — | 0 | 0 | 0 | — |
| s09 | 14.690 | — | — | 0 | 0 | 0 | — |
| s10 | 16.610 | — | — | 0 | 0 | 0 | — |
| s11 | 18.540 | — | — | 0 | 0 | 0 | — |
| s12 | 20.150 | — | — | 0 | 0 | 0 | — |
| s13 | 21.730 | — | — | 0 | 0 | 0 | — |
| s14 | 23.320 | — | — | 0 | 0 | 0 | — |

Residuo de distancia por sub-rayo (medida − esperada por trazado sobre el SDF del mundo): n = 150000, media = 0.0001 m, mediana |·| = 0.0001 m, P95 |·| = 0.0010 m, máx |·| = 0.0054 m.

## Prueba de pared (reducción `min`, sin ruido)

| Sensor | θ [°] | d_min [m] | σ d [m] | pared reconstruida desde el eje [m] | ¿ve el piso antes? |
|---|---|---|---|---|---|
| s00 | -2.46 | 0.9671 | 0.0000 | 0.9962 | sí, a 0.97 m |
| s01 ← evaluado | -0.54 | 2.9700 | 0.0000 | 2.9999 | no |
| s02 | 1.19 | 2.9702 | 0.0000 | 2.9996 | no |
| s03 | 3.08 | 2.9730 | 0.0000 | 2.9987 | no |
| s04 | 4.98 | 2.9791 | 0.0000 | 2.9978 | no |
| s05 | 6.93 | 2.9888 | 0.0000 | 2.9969 | no |
| s06 | 8.88 | 3.0020 | 0.0000 | 2.9960 | no |
| s07 | 10.81 | 3.0187 | 0.0000 | 2.9951 | no |
| s08 | 12.74 | 3.0390 | 0.0000 | 2.9942 | no |
| s09 | 14.69 | 3.0634 | 0.0000 | 2.9933 | no |
| s10 | 16.61 | 3.0913 | 0.0000 | 2.9923 | no |
| s11 | 18.54 | 3.1235 | 0.0000 | 2.9914 | no |
| s12 | 20.15 | 3.1536 | 0.0000 | 2.9906 | no |
| s13 | 21.73 | 3.1862 | 0.0000 | 2.9897 | no |
| s14 | 23.32 | 3.2221 | 0.0000 | 2.9889 | no |

Criterio: el sensor más cercano a 0° cuyo haz no ve el piso antes de la pared reporta 3.00 ± 0.03 m → s01: 2.9999 m → **cumple**.
