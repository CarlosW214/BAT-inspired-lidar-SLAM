# Mapeo 3D — comparación de corridas

Completitud: fracción del área de las superficies reales de la sala con algún punto medido a ≤ d (mide qué tan completa es la reconstrucción). Error: distancia de cada punto a la superficie real (mide la precisión). "1 imagen" = una pasada completa del servo; "todas" = todas las imágenes guardadas.

| Corrida | Sensor | Posiciones del servo | Imagen 3D tarda | Puntos por imagen | Puntos/m² | Completitud 2 cm | 5 cm | 10 cm | 5 cm objetos | 5 cm (todas) | Imágenes | Error medio | P95 | Cobertura sala | En movimiento | Esferas |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `tfmini_s_salon_objetos` | TFmini-S | 1 | 0.76 s | 5685 | 27 | 1.5 % | 14.1 % | 35.6 % | 0.4 % | 19.3 % | 3 | 1.9 cm | 4.7 cm | 0.563 | — | 0/4 |
| `tfmini_s_salon_objetos_cab_amplio` | TFmini-S | 5 | 3.79 s | 28410 | 132 | 6.2 % | 40.2 % | 79.3 % | 23.7 % | 50.9 % | 3 | 2.1 cm | 4.8 cm | 0.982 | 4.2 % | 0/4 |
| `tfmini_s_salon_objetos_cab_amplio_x3` | TFmini-S | 15 | 11.36 s | 85230 | 397 | 17.3 % | 76.6 % | 94.7 % | 41.7 % | 88.6 % | 3 | 2.1 cm | 4.8 cm | 0.984 | 1.5 % | 0/4 |
| `tfmini_s_salon_objetos_cab_amplio_x5` | TFmini-S | 25 | 18.94 s | 142050 | 662 | 25.5 % | 86.0 % | 95.5 % | 51.5 % | 92.3 % | 3 | 2.1 cm | 4.8 cm | 0.984 | 1.0 % | 0/4 |
