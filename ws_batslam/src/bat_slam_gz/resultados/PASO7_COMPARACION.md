# Paso 7 — servo de cabeceo: comparación de variantes

Mismo tiempo de medición en todas las filas: **3 vueltas** (sin cabeceo: las 3 vueltas del Paso 8; con cabeceo: la primera imagen 3D, que son K = 3 vueltas, una por posición del servo). Cobertura, piso y techo: `sala_vacia`. Error de mapa y esferas: `salon_objetos`. Criterio de elevación y % en movimiento: corrida completa.

| Sensor | Servo | Posiciones | Imagen 3D tarda | Cobertura | Zona cercana | Piso desde | Techo desde | En movimiento | Elevación ±0.1° | Error medio (salón) | % ≤ 10 cm | Esferas (3 vueltas) | Esferas (corrida completa) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| TFmini-S | sin cabeceo | 0° | 0.76 s | 0.815 | 0.997 | 1.47 m | 4.67 m | — | sí | 3.3 cm | 94.7 % | 0/4 | 0/4 |
| TFmini-S | guia | +0.0°, +2.0°, +4.0° | 2.27 s | 0.872 | 0.997 | 1.47 m | 4.00 m | 0.5 % | sí | 3.4 cm | 94.4 % | 0/4 | 0/4 |
| TFmini-S | amplio | -31.7°, +0.0°, +31.7° | 2.27 s | 0.971 | 0.999 | 0.08 m | 1.46 m | 7.0 % | sí | 2.1 cm | 97.7 % | 0/4 | 0/4 |
| TF-Nova | sin cabeceo | 0° | 0.42 s | 0.541 | 0.997 | 0.97 m | 5.92 m | — | sí | 7.6 cm | 79.5 % | 1/4 | 1/4 |
| TF-Nova | guia | +0.0°, +2.0°, +4.0° | 1.26 s | 0.756 | 0.998 | 0.97 m | 4.95 m | 0.9 % | sí | 8.1 cm | 78.2 % | 1/4 | 2/4 |
| TF-Nova | amplio | -26.8°, +0.0°, +26.8° | 1.26 s | 0.814 | 0.999 | 0.10 m | 2.15 m | 10.6 % | sí | 4.2 cm | 89.3 % | 0/4 | 0/4 |
