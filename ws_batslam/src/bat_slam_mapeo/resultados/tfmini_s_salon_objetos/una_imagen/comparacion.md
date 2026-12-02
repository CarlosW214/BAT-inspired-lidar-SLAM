# TFmini-S en `salon_objetos`

Datos: `/home/carlo/Bat_SLAM/ws_batslam/src/bat_slam_mapeo/resultados/tfmini_s_salon_objetos` (1 vueltas, 5685 puntos, 0 mediciones sin retorno). Reducción: **media_ponderada**, σ = 0.03 m.

## Mapeo 3D

1 posiciones del servo: una imagen 3D tarda 0.76 s en el dispositivo real (0.8 s en total), 5685 puntos por imagen, 27 puntos/m² de superficie.

Completitud: fracción del área de las superficies reales de la sala (212 m², muestreadas cada 2.5 cm) con algún punto a ≤ d.

| d | Total | Piso, techo y paredes | Objetos |
|---|---|---|---|
| 2cm | 1.5 % | 1.6 % | 0.0 % |
| 5cm | 14.1 % | 14.7 % | 0.4 % |
| 10cm | 35.6 % | 37.2 % | 2.2 % |

Completitud a 5 cm por objeto: mesa_1 0 %, mesa_2 0 %, mesa_3 0 %, objetivo_h010 0 %, objetivo_h050 0 %, objetivo_h100 0 %, objetivo_h150 0 %, pared_xn 21 %, pared_xp 22 %, pared_yn 24 %, pared_yp 24 %, piso 0 %, poste 5 %, silla_1 0 %, silla_2 0 %, silla_3 0 %, techo 17 %

## Python (`esperado`) vs Gazebo

| Métrica | Python | Gazebo | Diferencia abs. | Criterio | ¿Cumple? |
|---|---|---|---|---|---|
| cobertura volumétrica [fracción] | — | 0.563 | — | ≤ 0.03 (3 p.p.) | — |
| cobertura zona cercana (r ≤ 2 m, z ≤ 0.5 m) | — | 0.000 | — | — | — |

## Error de mapa (distancia punto-superficie)

| Media | RMSE | P95 | Máx. | % ≤ 10 cm |
|---|---|---|---|---|
| 0.0192 m | 0.0276 m | 0.0470 m | 0.298 m | 99.4 % |

## Esferas de prueba (10 cm)

| Objeto | Puntos a ≤ 10 cm | ¿Detectado? |
|---|---|---|
| objetivo_h010 | 0 | **no** |
| objetivo_h050 | 0 | **no** |
| objetivo_h100 | 0 | **no** |
| objetivo_h150 | 0 | **no** |
