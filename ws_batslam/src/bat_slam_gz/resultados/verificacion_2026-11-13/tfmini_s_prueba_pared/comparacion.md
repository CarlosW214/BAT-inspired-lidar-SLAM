# TFmini-S en `prueba_pared`

Datos: `/home/carlo/Bat_SLAM/ws_batslam/src/bat_slam_gz/resultados/verificacion_2026-11-13/tfmini_s_prueba_pared` (3 vueltas, 17055 puntos, 0 mediciones sin retorno). Reducción: **media_ponderada**, σ = 0.03 m.

## Error de mapa (distancia punto-superficie)

| Media | RMSE | P95 | Máx. | % ≤ 10 cm |
|---|---|---|---|---|
| 0.0218 m | 0.0265 m | 0.0482 m | 0.116 m | 100.0 % |

## Elevación de cada sensor (impactos en superficies horizontales)

| Sensor | θ YAML [°] | θ medido [°] | Error [°] | sub-rayos | imposibles | ocluidos | ±0.1° |
|---|---|---|---|---|---|---|---|
| s00 | -0.810 | -0.8312 | -0.0212 | 3964 | 0 | 0 | sí |
| s01 | 1.230 | — | — | 0 | 0 | 0 | — |
| s02 | 3.340 | — | — | 0 | 0 | 0 | — |
| s03 | 5.450 | — | — | 0 | 0 | 0 | — |
| s04 | 7.570 | — | — | 0 | 0 | 0 | — |
| s05 | 9.660 | — | — | 0 | 0 | 0 | — |
| s06 | 11.760 | — | — | 0 | 0 | 0 | — |
| s07 | 13.870 | — | — | 0 | 0 | 0 | — |
| s08 | 15.950 | — | — | 0 | 0 | 0 | — |
| s09 | 18.040 | — | — | 0 | 0 | 0 | — |
| s10 | 20.130 | — | — | 0 | 0 | 0 | — |
| s11 | 22.240 | — | — | 0 | 0 | 0 | — |
| s12 | 24.350 | — | — | 0 | 0 | 0 | — |
| s13 | 26.460 | — | — | 0 | 0 | 0 | — |
| s14 | 28.560 | — | — | 0 | 0 | 0 | — |

Residuo de distancia por sub-rayo (medida − esperada por trazado sobre el SDF del mundo): n = 150000, media = -0.0011 m, mediana |·| = 0.0005 m, P95 |·| = 0.0016 m, máx |·| = 0.0559 m.

## Prueba de pared (reducción `min`, sin ruido)

| Sensor | θ [°] | d_min [m] | σ d [m] | pared reconstruida desde el eje [m] | ¿ve el piso antes? |
|---|---|---|---|---|---|
| s00 (más cercano a 0°) | -0.81 | 1.4724 | 0.0000 | 1.5023 | sí, a 1.49 m |
| s01 ← evaluado | 1.23 | 2.9700 | 0.0000 | 2.9993 | no |
| s02 | 3.34 | 2.9721 | 0.0000 | 2.9971 | no |
| s03 | 5.45 | 2.9783 | 0.0000 | 2.9948 | no |
| s04 | 7.57 | 2.9886 | 0.0000 | 2.9926 | no |
| s05 | 9.66 | 3.0029 | 0.0000 | 2.9903 | no |
| s06 | 11.76 | 3.0214 | 0.0000 | 2.9880 | no |
| s07 | 13.87 | 3.0444 | 0.0000 | 2.9857 | no |
| s08 | 15.95 | 3.0716 | 0.0000 | 2.9833 | no |
| s09 | 18.04 | 3.1035 | 0.0000 | 2.9809 | no |
| s10 | 20.13 | 3.1403 | 0.0000 | 2.9785 | no |
| s11 | 22.24 | 3.1827 | 0.0000 | 2.9759 | no |
| s12 | 24.35 | 3.2307 | 0.0000 | 2.9733 | no |
| s13 | 26.46 | 3.2847 | 0.0000 | 2.9706 | no |
| s14 | 28.56 | 3.3448 | 0.0000 | 2.9678 | no |

Criterio: el sensor más cercano a 0° cuyo haz no ve el piso antes de la pared reporta 3.00 ± 0.03 m → s01: 2.9993 m → **cumple**.
Nota: s00 es el más cercano a 0° pero su haz ve el piso a 1.49 m, antes de la pared; se evalúa s01.
