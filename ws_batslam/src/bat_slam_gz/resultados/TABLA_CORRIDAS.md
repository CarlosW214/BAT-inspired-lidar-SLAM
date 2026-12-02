# Resumen de corridas en Gazebo — Objetivo específico 1

| Corrida | Sensor | Mundo | Reducción | Vueltas | Puntos | Cobertura GZ | Cobertura Py | Piso GZ | Piso Py | Techo GZ | Techo Py | Error medio | RMSE | P95 | % ≤ umbral | Pared | Esferas detectadas |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `tf_nova_prueba_pared` | TF-Nova | prueba_pared | media_ponderada | 3 | 17190 | — | — | — | — | — | — | 0.0184 | 0.0231 | 0.0448 | 100.0 % | 2.9999 ✓ | — |
| `tf_nova_sala_vacia` | TF-Nova | sala_vacia | media_ponderada | 3 | 17190 | 0.541 | 0.344 | 0.966 | 0.973 | 5.920 | 5.920 | 0.0287 | 0.0621 | 0.0838 | 95.5 % | — | — |
| `tf_nova_sala_vacia_cab_amplio` | TF-Nova | sala_vacia | media_ponderada | 3 | 51570 | 0.826 | 0.344 | 0.095 | 0.973 | 2.151 | 5.920 | 0.0160 | 0.0375 | 0.0414 | 98.5 % | — | — |
| `tf_nova_sala_vacia_cab_guia` | TF-Nova | sala_vacia | media_ponderada | 3 | 51570 | 0.760 | 0.344 | 0.966 | 0.973 | 4.950 | 5.920 | 0.0287 | 0.0622 | 0.0850 | 95.5 % | — | — |
| `tf_nova_salon_objetos_cab_amplio` | TF-Nova | salon_objetos | media_ponderada | 3 | 51570 | — | — | — | — | — | — | 0.0423 | 0.1024 | 0.2463 | 89.3 % | — | 0/4 |
| `tf_nova_salon_objetos_cab_guia` | TF-Nova | salon_objetos | media_ponderada | 3 | 51570 | — | — | — | — | — | — | 0.0805 | 0.1626 | 0.3485 | 78.2 % | — | 2/4 |
| `tf_nova_salon_objetos_media` | TF-Nova | salon_objetos | media | 3 | 17190 | — | — | — | — | — | — | 0.0648 | 0.1341 | 0.2645 | 81.5 % | — | 1/4 |
| `tf_nova_salon_objetos_media_ponderada` | TF-Nova | salon_objetos | media_ponderada | 3 | 17190 | — | — | — | — | — | — | 0.0763 | 0.1561 | 0.3390 | 79.5 % | — | 1/4 |
| `tf_nova_salon_objetos_min` | TF-Nova | salon_objetos | min | 3 | 17190 | — | — | — | — | — | — | 0.1276 | 0.1791 | 0.3715 | 54.1 % | — | 1/4 |
| `tfmini_s_prueba_pared` | TFmini-S | prueba_pared | media_ponderada | 3 | 17055 | — | — | — | — | — | — | 0.0218 | 0.0265 | 0.0482 | 100.0 % | 2.9993 ✓ | — |
| `tfmini_s_sala_vacia` | TFmini-S | sala_vacia | media_ponderada | 3 | 17055 | 0.815 | 0.794 | 1.471 | 1.486 | 4.674 | 4.677 | 0.0186 | 0.0251 | 0.0483 | 99.5 % | — | — |
| `tfmini_s_sala_vacia_cab_amplio` | TFmini-S | sala_vacia | media_ponderada | 3 | 51150 | 0.978 | 0.794 | 0.084 | 1.486 | 1.459 | 4.677 | 0.0148 | 0.0203 | 0.0408 | 99.8 % | — | — |
| `tfmini_s_sala_vacia_cab_guia` | TFmini-S | sala_vacia | media_ponderada | 3 | 51150 | 0.872 | 0.794 | 1.471 | 1.486 | 3.995 | 4.677 | 0.0180 | 0.0246 | 0.0482 | 99.6 % | — | — |
| `tfmini_s_salon_objetos` | TFmini-S | salon_objetos | media_ponderada | 3 | 17055 | — | — | — | — | — | — | 0.0328 | 0.0746 | 0.1162 | 94.7 % | — | 0/4 |
| `tfmini_s_salon_objetos_cab_amplio` | TFmini-S | salon_objetos | media_ponderada | 3 | 51150 | — | — | — | — | — | — | 0.0211 | 0.0485 | 0.0483 | 97.7 % | — | 0/4 |
| `tfmini_s_salon_objetos_cab_guia` | TFmini-S | salon_objetos | media_ponderada | 3 | 51150 | — | — | — | — | — | — | 0.0341 | 0.0813 | 0.1269 | 94.3 % | — | 0/4 |
