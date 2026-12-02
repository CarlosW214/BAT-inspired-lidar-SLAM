# TF-Nova en `sala_vacia`

Datos: `/home/carlo/Bat_SLAM/ws_batslam/src/bat_slam_gz/resultados/verificacion_2026-11-13/tf_nova_sala_vacia` (3 vueltas, 17190 puntos, 0 mediciones sin retorno). Reducción: **media_ponderada**, σ = 0.025 m.

## Python (`esperado`) vs Gazebo

| Métrica | Python | Gazebo | Diferencia abs. | Criterio | ¿Cumple? |
|---|---|---|---|---|---|
| cobertura volumétrica [fracción] | 0.344 | 0.541 | 0.196 | ≤ 0.03 (3 p.p.) | **no** |
| cobertura zona cercana (r ≤ 2 m, z ≤ 0.5 m) | 0.333 | 0.997 | 0.664 | — | — |
| piso visible desde [m] (huella del haz, desde la cara del sensor) | 0.973 | 0.966 | 0.007 | ≤ 0.10 m | sí |
| techo visible desde [m] (huella del haz, desde la cara del sensor) | 5.920 | 5.920 | 0.000 | — | — |

### Piso / techo visibles desde (todas las variantes)

| Superficie | sub-rayos, desde la cara del sensor | sub-rayos, desde el eje | puntos reducidos, desde el sensor | puntos reducidos, desde el eje |
|---|---|---|---|---|
| piso | 0.966 | 0.996 | 1.043 | 1.073 |
| techo | 5.920 | 5.950 | 6.000 | 6.030 |

## Error de mapa (distancia punto-superficie)

| Media | RMSE | P95 | Máx. | % ≤ 10 cm |
|---|---|---|---|---|
| 0.0287 m | 0.0621 m | 0.0838 m | 0.496 m | 95.5 % |

## Elevación de cada sensor (impactos en superficies horizontales)

| Sensor | θ YAML [°] | θ medido [°] | Error [°] | sub-rayos | imposibles | ocluidos | ±0.1° |
|---|---|---|---|---|---|---|---|
| s00 | -2.460 | -2.4553 | 0.0047 | 10027 | 0 | 0 | sí |
| s01 | -0.540 | -0.5411 | -0.0011 | 5013 | 0 | 0 | sí |
| s02 | 1.190 | — | — | 0 | 0 | 0 | — |
| s03 | 3.080 | — | — | 0 | 0 | 0 | — |
| s04 | 4.980 | — | — | 0 | 0 | 0 | — |
| s05 | 6.930 | — | — | 0 | 0 | 0 | — |
| s06 | 8.880 | — | — | 0 | 0 | 0 | — |
| s07 | 10.810 | — | — | 0 | 0 | 0 | — |
| s08 | 12.740 | — | — | 0 | 0 | 0 | — |
| s09 | 14.690 | 14.6920 | 0.0020 | 1038 | 0 | 0 | sí |
| s10 | 16.610 | 16.6114 | 0.0014 | 3572 | 0 | 0 | sí |
| s11 | 18.540 | 18.5415 | 0.0015 | 8333 | 0 | 0 | sí |
| s12 | 20.150 | 20.1511 | 0.0011 | 9978 | 0 | 0 | sí |
| s13 | 21.730 | 21.7313 | 0.0013 | 10055 | 0 | 0 | sí |
| s14 | 23.320 | 23.3214 | 0.0014 | 9917 | 0 | 0 | sí |

Residuo de distancia por sub-rayo (medida − esperada por trazado sobre el SDF del mundo): n = 150000, media = 0.0001 m, mediana |·| = 0.0015 m, P95 |·| = 0.0066 m, máx |·| = 0.0117 m.
