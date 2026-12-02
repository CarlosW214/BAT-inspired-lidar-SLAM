# Simulación del interruptor de carga de un LiDAR (AO3401A + 2N7002)

Circuito de `obj_2/C_100/LiDAR.kicad_sch`: Q1 AO3401A, R11 10 k, C1 4.7 µF (gate–source), C2 100 nF (gate–drain, controla la pendiente), R13, Q3 2N7002, R14 100 Ω y R15 10 k. Se comparan **R13 = 15 kΩ** y **R13 = 1 kΩ** en LTspice 24.1.4.

## Archivos

| Archivo | Contenido |
|---|---|
| `load_switch_LiDAR.asc` | Esquemático de LTspice. Se puede abrir y correr desde LTspice; también corre en lote. |
| `AO3401A_aprox.lib` | Modelo VDMOS **aproximado** del AO3401A (ver "Limitaciones") |
| `verif_modelo_AO3401A.cir` / `.log` | Verificación del modelo contra el datasheet |
| `load_switch_LiDAR.net` / `.log` / `.raw` | Netlist, mediciones (`.meas`) y formas de onda de la última corrida |
| `graficar.py` | Lee el `.raw` y genera `graficas/` |
| `graficas/` | 1 encendido · 2 detalle del encendido con 1 k · 3 pulsos de carga · 4 apagado · 5 ciclo completo |
| `datasheets/AO3401A_AOS.pdf` | Datasheet oficial (Rev 3.1, dic-2023) |

Para repetirla:

```
LTspice.exe -netlist load_switch_LiDAR.asc
LTspice.exe -b load_switch_LiDAR.net
python graficar.py
```

## Condiciones

- **Fuente:** +5 V con 10 mΩ en serie.
- **LiDAR_EN:** 0 → 3.3 V en t = 10 ms y vuelve a 0 en t = 310 ms.
- **Carga (un TFmini):** 36 Ω (140 mA, el promedio del TFmini-S) y 10 µF de entrada del sensor (supuesto). Además, pulsos de 0.66 A de 1 ms cada 10 ms entre 150 y 300 ms, que dan el pico total de ~0.8 A del datasheet del TFmini (la forma del pulso es supuesta).
- **Dispersión del MOSFET:** se simulan el VGS(th) típico del AO3401A (−0.9 V) y el máximo del datasheet (−1.3 V).
- **Corridas:** 4 (`.step` de R13 × VGS(th)).

## Verificación del modelo AO3401A

| Parámetro | Datasheet (típ.) | Modelo |
|---|---|---|
| RDS(on) @ −10 V, −4 A | 41 mΩ | 41.0 mΩ |
| RDS(on) @ −4.5 V, −3.5 A | 47 mΩ | 47.3 mΩ |
| RDS(on) @ −2.5 V, −2.5 A | 60 mΩ | 61.6 mΩ |
| VGS(th) @ −250 µA | −0.9 V (−0.5 a −1.3) | −0.88 V |
| VSD @ 1 A | −0.7 V | −0.71 V |

## Resultados

| Métrica | 15 k, Vth típ. | 15 k, Vth máx. | **1 k, Vth típ.** | **1 k, Vth máx.** |
|---|---|---|---|---|
| VGS de Q1 encendido | −1.97 V | −1.97 V | −4.54 V | −4.54 V |
| RDS(on) a 140 mA | 74 mΩ | 102 mΩ | 47 mΩ | 48 mΩ |
| Caída en Q1 a 140 mA | 10 mV | 14 mV | 6.5 mV | 6.7 mV |
| Caída en Q1 en el pulso de 0.8 A | 59 mV | 83 mV | 38 mV | 39 mV |
| Retardo de EN a 10 % de la salida | 20.3 ms | 36.1 ms | 1.19 ms | 1.75 ms |
| Retardo de EN a 90 % de la salida | 25.6 ms | 45.6 ms | 1.42 ms | 2.00 ms |
| Subida 10 → 90 % | 5.3 ms | 9.5 ms | 0.23 ms | 0.25 ms |
| Corriente pico al encender | 0.145 A | 0.141 A | 0.39 A | 0.35 A |
| Potencia pico en Q1 | 0.20 W | 0.19 W | 0.73 W | 0.67 W |
| Energía en Q1 al encender | 1.1 mJ | 1.8 mJ | 0.28 mJ | 0.29 mJ |
| Potencia promedio en Q1 con pulsos | 5.9 mW | 8.2 mW | 3.8 mW | 3.9 mW |
| Retardo de EN↓ a 90 % de la salida | 29.8 ms | 14.0 ms | 69.2 ms | 53.4 ms |
| Retardo de EN↓ a 10 % de la salida | 38.1 ms | 20.0 ms | 77.6 ms | 59.4 ms |
| Corriente de control (por R13) | 0.20 mA | 0.20 mA | 0.45 mA | 0.45 mA |

## Conclusiones

1. **Los dos valores funcionan con el AO3401A**, a diferencia del AOD4185, que con VGS = −2 V podía no encender. Con R13 = 15 k:
   - El MOSFET queda a medio encender: RDS(on) de 74 a 102 mΩ, contra 47 mΩ.
   - El tiempo de encendido cambia mucho según el VGS(th) de cada pieza: de 20 a 36 ms.
   - Q1 pasa de 5 a 10 ms en zona lineal.
2. **Con R13 = 1 k el MOSFET se satura bien.** RDS(on) ≈ 47 mΩ, igual al datasheet a −4.5 V, y prácticamente no depende de VGS(th). El encendido es rápido y repetible: 1.2–1.8 ms.
3. **Corriente de arranque con 1 k.** Es de 0.39 A durante ~0.25 ms, para cargar los 10 µF supuestos del sensor; C2 limita la pendiente. Q1 disipa 0.73 W solo durante ese instante (0.28 mJ), muy por debajo de lo que soporta un SOT-23. Si se encendieran los 15 sensores a la vez serían ~5.8 A de pico. Escalonando los EN con ≥ 5 ms de separación no se suman.
4. **Con 15 k el arranque ya es suave por sí solo.** No hay pico por encima de la corriente de carga, pero a cambio el tiempo es lento e impreciso.
5. **El apagado es lento en ambos casos.** Lo fija C1 descargándose por R11: 10 k × 4.7 µF = 47 ms. La salida tarda en caer 20–40 ms con 15 k y 60–80 ms con 1 k. Para reiniciar un sensor, mantén LiDAR_EN en bajo **≥ 150 ms**. Si se quiere un apagado más rápido, hay que bajar C1 o R11, lo que también acelera el encendido.
6. **Recomendación: R13 = 1 kΩ**, con encendido escalonado desde la FPGA.

## Limitaciones

- AOS no publica un modelo SPICE descargable del AO3401A. `AO3401A_aprox.lib` es un VDMOS ajustado a mano a los valores típicos del datasheet. Las capacitancias internas son aproximadas, pero aquí casi no influyen frente a C1 = 4.7 µF y C2 = 100 nF.
- El 2N7002 usa el modelo de la biblioteca estándar de LTspice (Fairchild).
- Son supuestos: la carga del TFmini (10 µF de entrada, la forma de los pulsos de 0.8 A) y la fuente casi ideal. No se incluyen inductancias de cables ni pistas. Temperatura de 27 °C.
