# TFmini-S en `sala_vacia`

Datos: `/home/carlo/Bat_SLAM/ws_batslam/src/bat_slam_gz/resultados/verificacion_2026-11-13/tfmini_s_sala_vacia` (3 vueltas, 17055 puntos, 0 mediciones sin retorno). Reducción: **media_ponderada**, σ = 0.03 m.

## Python (`esperado`) vs Gazebo

| Métrica | Python | Gazebo | Diferencia abs. | Criterio | ¿Cumple? |
|---|---|---|---|---|---|
| cobertura volumétrica [fracción] | 0.794 | 0.815 | 0.020 | ≤ 0.03 (3 p.p.) | sí |
| cobertura zona cercana (r ≤ 2 m, z ≤ 0.5 m) | 0.741 | 0.997 | 0.255 | — | — |
| piso visible desde [m] (huella del haz, desde la cara del sensor) | 1.486 | 1.471 | 0.015 | ≤ 0.10 m | sí |
| techo visible desde [m] (huella del haz, desde la cara del sensor) | 4.677 | 4.674 | 0.003 | — | — |

### Piso / techo visibles desde (todas las variantes)

| Superficie | sub-rayos, desde la cara del sensor | sub-rayos, desde el eje | puntos reducidos, desde el sensor | puntos reducidos, desde el eje |
|---|---|---|---|---|
| piso | 1.471 | 1.501 | 1.974 | 2.004 |
| techo | 4.674 | 4.704 | 4.849 | 4.879 |

## Error de mapa (distancia punto-superficie)

| Media | RMSE | P95 | Máx. | % ≤ 10 cm |
|---|---|---|---|---|
| 0.0186 m | 0.0251 m | 0.0483 m | 0.129 m | 99.5 % |

## Elevación de cada sensor (impactos en superficies horizontales)

| Sensor | θ YAML [°] | θ medido [°] | Error [°] | sub-rayos | imposibles | ocluidos | ±0.1° |
|---|---|---|---|---|---|---|---|
| s00 | -0.810 | -0.8476 | -0.0376 | 5976 | 0 | 0 | sí |
| s01 | 1.230 | — | — | 0 | 0 | 0 | — |
| s02 | 3.340 | — | — | 0 | 0 | 0 | — |
| s03 | 5.450 | — | — | 0 | 0 | 0 | — |
| s04 | 7.570 | — | — | 0 | 0 | 0 | — |
| s05 | 9.660 | — | — | 0 | 0 | 0 | — |
| s06 | 11.760 | — | — | 0 | 0 | 0 | — |
| s07 | 13.870 | 13.8946 | 0.0246 | 295 | 0 | 0 | sí |
| s08 | 15.950 | 15.9743 | 0.0243 | 2249 | 0 | 0 | sí |
| s09 | 18.040 | 18.0641 | 0.0241 | 5936 | 0 | 0 | sí |
| s10 | 20.130 | 20.1047 | -0.0253 | 9808 | 0 | 0 | sí |
| s11 | 22.240 | 22.2147 | -0.0253 | 9993 | 0 | 0 | sí |
| s12 | 24.350 | 24.3247 | -0.0253 | 10037 | 0 | 0 | sí |
| s13 | 26.460 | 26.4344 | -0.0256 | 9959 | 0 | 0 | sí |
| s14 | 28.560 | 28.5344 | -0.0256 | 10018 | 0 | 0 | sí |

Residuo de distancia por sub-rayo (medida − esperada por trazado sobre el SDF del mundo): n = 150000, media = -0.0028 m, mediana |·| = 0.0050 m, P95 |·| = 0.0216 m, máx |·| = 0.2270 m.
