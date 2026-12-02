# TFmini-S en `salon_objetos`

Datos: `/home/carlo/Bat_SLAM/ws_batslam/src/bat_slam_mapeo/resultados/tfmini_s_salon_objetos` (3 vueltas, 17055 puntos, 0 mediciones sin retorno). Reducción: **media_ponderada**, σ = 0.03 m.

## Mapeo 3D

1 posiciones del servo: una imagen 3D tarda 0.76 s en el dispositivo real (2.3 s en total), 5685 puntos por imagen, 80 puntos/m² de superficie.

Completitud: fracción del área de las superficies reales de la sala (212 m², muestreadas cada 2.5 cm) con algún punto a ≤ d.

| d | Total | Piso, techo y paredes | Objetos |
|---|---|---|---|
| 2cm | 3.8 % | 3.9 % | 0.1 % |
| 5cm | 19.3 % | 20.2 % | 1.2 % |
| 10cm | 38.0 % | 39.7 % | 4.7 % |

Completitud a 5 cm por objeto: mesa_1 0 %, mesa_2 0 %, mesa_3 0 %, objetivo_h010 0 %, objetivo_h050 0 %, objetivo_h100 0 %, objetivo_h150 0 %, pared_xn 29 %, pared_xp 30 %, pared_yn 32 %, pared_yp 32 %, piso 0 %, poste 12 %, silla_1 0 %, silla_2 0 %, silla_3 0 %, techo 23 %

## Error de mapa (distancia punto-superficie)

| Media | RMSE | P95 | Máx. | % ≤ 10 cm |
|---|---|---|---|---|
| 0.0191 m | 0.0271 m | 0.0468 m | 0.298 m | 99.3 % |

## Esferas de prueba (10 cm)

| Objeto | Puntos a ≤ 10 cm | ¿Detectado? |
|---|---|---|
| objetivo_h010 | 0 | **no** |
| objetivo_h050 | 0 | **no** |
| objetivo_h100 | 0 | **no** |
| objetivo_h150 | 0 | **no** |
