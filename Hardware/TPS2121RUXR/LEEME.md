# TI TPS2121RUXR: power MUX de 2 entradas

Multiplexor de alimentación de 2.8–22 V con 56 mΩ y hasta 4.5 A. Conmuta entre dos fuentes sin cortes, con prioridad ajustable (PR1/CP2) y protección de sobrevoltaje por entrada (OV1/OV2). Encapsulado VQFN-HR-12 de 2 × 2.5 mm (RUX0012A). En LCSC es la **C485916**.

## Carpetas

| Ruta | Contenido |
|---|---|
| `datasheet/TPS2121_SLVSEA3F_TI.pdf` | Datasheet TPS212x SLVSEA3F, Rev. F (agosto 2020), 45 páginas, descargado de ti.com |
| `kicad/TPS2121RUXR.kicad_sym` | Símbolo propio, dispuesto como el diagrama simplificado del datasheet: fuente 1 (IN1, PR1, OV1) arriba a la izquierda y fuente 2 (IN2, CP2, OV2) abajo; OUT, ST, SS e ILM a la derecha; GND abajo. OUT (pines 1 y 8) apilado |
| `kicad/TPS2121RUXR.pretty/` | Huella `VQFN-HR-12_L2.5-W2.0-P0.50-BL` |
| `kicad/TPS2121RUXR.3dshapes/` | Modelo 3D (`.wrl` y `.step`) |
| `kicad/original_LCSC/` | Salida sin tocar de `easyeda2kicad`; se guarda solo como referencia |

Las carpetas `kicad/TPS2121RUXR.*` las genera `../generar_libs_lcsc.py`. Para cambiarlas, edita el script y vuelve a correrlo.

## Uso en KiCad

1. **Una vez por PC:** en Preferencias > Configurar rutas, agrega la variable `BATSLAM_HW` con la ruta de la carpeta `Hardware` del repo (en esta PC, `D:/Bat SLAM/Hardware`). La huella busca ahí el modelo 3D.
2. Agrega `kicad/TPS2121RUXR.kicad_sym` como librería de símbolos y `kicad/TPS2121RUXR.pretty` como librería de huellas, las dos con el alias **TPS2121RUXR**.

## Verificación contra el datasheet

**Pinout** (tabla "Pin Functions", columna TPS2121 VQFN-HR):

| Pin | Nombre | Tipo en el símbolo | Función |
|---|---|---|---|
| 7 | IN1 | power_in | Entrada de la fuente 1 |
| 2 | IN2 | power_in | Entrada de la fuente 2 |
| 1, 8 | OUT | power_out | Salida |
| 6 | PR1 | input | Prioridad: se compara con CP2 o con VREF de 1.06 V. A GND si no se usa |
| 3 | CP2 | input | Referencia externa para PR1. A GND si no se usa |
| 5 | OV1 | input | Supervisor de sobrevoltaje de IN1. A GND si no se usa |
| 4 | OV2 | input | Supervisor de sobrevoltaje de IN2. A GND si no se usa |
| 9 | ST | open_collector | Estado: alto = IN1, bajo = IN2. Open-drain con pull-up; a GND si no se usa |
| 10 | ILM | passive | Resistencia a GND que fija el límite de corriente |
| 11 | SS | passive | Capacitor que fija el arranque suave y el tiempo de asentamiento |
| 12 | GND | power_in | Tierra |

**Huella** (página 39, "Example Board Layout" de RUX0012A): KiCad no tiene una equivalente. La de LCSC coincide con el ejemplo de TI girado 90°, sin espejo:

| Elemento | Ejemplo de TI y huella de LCSC |
|---|---|
| Pads de señal | 8 de 0.2 × 0.6 mm, a 0.5 mm de paso, centrados a ±1.15 mm |
| Pads de potencia (IN1, IN2, OUT) | 4 de 1.05 × 0.4 mm, separados 0.7 × 1.35 mm entre centros |

TI dibuja una vía dentro de cada pad de potencia ("VIA TYP"); la huella de LCSC no las tiene. Si las corrientes son altas, conviene agregarlas en el PCB.

## Conexión en Bat SLAM: OR-ing entre LiPo 4S y USB-C

Modo **"Highest Voltage Operation (VCOMP)"** (datasheet §10.5 y tabla 9-3): con PR1 y CP2 a GND, el TPS2121 compara las dos entradas y pasa la de mayor voltaje. Si solo hay una fuente válida, pasa esa. La fuente que no conduce queda bloqueada en los dos sentidos (FET espalda con espalda), así que la LiPo nunca alimenta el VBUS del conector.

| Entrada | Fuente | Rango |
|---|---|---|
| IN1 | LiPo 4S | 12.0 V (3.0 V/celda, vacía) a 16.8 V (4.2 V/celda, llena) |
| IN2 | USB-C PD, después del PMOS AONR21357 | 15 V ±5 % con contrato; 5 V antes del contrato (HUSB238_002DD) |

USB-C va en IN2 por dos razones:
- Con voltajes iguales gana IN2: entra si IN2 ≥ IN1 − 0.28 V (típico). Si por accidente se conectan las dos en el banco, la USB tiende a alimentar y se ahorra la batería.
- ST indica cuál conduce.

### Pines

| Pin | Conexión | Valor | Por qué |
|---|---|---|---|
| 7 IN1 | Conector de la batería (polarizado, p. ej. XT60) | TVS1800DRVR (C2649846) a GND junto al conector; electrolítico de 47–100 µF / 35 V en la entrada; 1 µF / 50 V X7R pegado al pin | TI (§10.7) mide picos de más de 30 V al conectar 12 V con cable largo, por encima de los 24 V máximos. Con el TVS1800 quedan en 19.3 V. El electrolítico amortigua el timbre (§11). Su V_RWM de 18 V admite una 4S llena (16.8 V) y una 4S HV (17.4 V) |
| 2 IN2 | Drain del AONR21357 | 1 µF / 50 V X7R pegado al pin | El TVS1800 de VBUS ya está en el conector (ver `../HUSB238_002DD/LEEME.md`) |
| 1, 8 OUT | Entrada del SY8368 | Sus 2 × 10 µF / 50 V cuentan como capacitancia de salida | |
| 6 PR1 | GND | — | Sin prioridad fija |
| 3 CP2 | GND | — | Modo VCOMP. La conmutación tarda hasta 100 µs; la rápida de 5 µs solo existe con CP2 ≥ VREF |
| 5 OV1 | Divisor desde IN1: 1.6 MΩ arriba, 100 kΩ abajo (1 %) | Corta a 18.0 V (17.2–18.7 V por tolerancia de VREF); reconecta a 17.7 V | Opcional: si no se usa, OV1 a GND. Desconecta la salida con una batería equivocada. Consume ~10 µA de la batería |
| 4 OV2 | Igual que OV1, desde IN2 | Corta a 18.0 V | Opcional. Protege si el HUSB238 llega a pedir 20 V (R_VSET abierta = 20 V) |
| 10 ILM | 30.1 kΩ a GND (1 %) | Límite de 3.5 A típico (3.0–4.0 A). Fórmula de §9.3.2 con la tabla 7.5: I_LM = 65.2 / R_ILM^0.861, con R en kΩ | Peor caso de entrada: 25 W de salida a 5 V (punto de diseño del SY8368) / 0.9 a 12 V = 2.3 A |
| 11 SS | 100 nF a GND (X7R) | ~800 V/s (tabla 9-1): rampa de 15 V en ~19 ms; corriente de arranque < 0.1 A con ~70 µF a la salida | También es el tiempo de asentamiento de cada entrada. Ayuda con los rebotes al conectar la batería |
| 9 ST | 10 kΩ a 3.3 V, a un GPIO del STM32 | Alto = LiPo (IN1); bajo = USB (IN2) | Open-drain, máximo 6 V: nunca jalarlo a la batería. A GND si no se usa |
| 12 GND | Plano de tierra | — | |

### Térmica y layout

- A 2.3 A: P = 2.3² × 85 mΩ (R_ON máx. a 85 °C) ≈ 0.45 W, es decir, unos +32 °C con θJA = 72 °C/W.
- §12: pistas cortas y anchas en IN1, IN2 y OUT, con vías en los pads de potencia (la huella de LCSC no las trae).
- Capacitores cerámicos lo más cerca posible de los pines.

### Lo que el TPS2121 no resuelve

- **5 V antes del contrato PD.** Con la 002DD y sin batería, OUT recibe 5 V durante unos cientos de ms. El SY8368 no regula 5 V con 5 V de entrada: queda en caída, unos 4.2 V. Además, la fuente USB solo garantiza la corriente que anuncia en CC (0.5–3 A) hasta que hay contrato. Hace falta un corte por bajo voltaje en el EN del SY8368.
  - El EN es un umbral lógico impreciso (enciende con más de 0.8 V, apaga con menos de 0.4 V). Un divisor (p. ej. 130 k / 10 k) solo garantiza que enciende entre 5.6 V y 11.2 V. Sirve para los 5 V previos al contrato, pero no para proteger la batería.
  - Un supervisor de voltaje con umbral preciso resuelve las dos cosas.
- **Sobredescarga de la LiPo.** El TPS2121 solo tiene UVLO fijo de 2.65 V. Hace falta el supervisor anterior o que el STM32 mida la batería con un ADC y apague las cargas.
- **Consumo con todo apagado.** El TPS2121 consume 300–400 µA más el SY8368 y los divisores. Con la batería conectada siempre hay consumo: hace falta un interruptor o desconectar el XT60 al guardar.
- **Polaridad invertida de la batería.** IN1 aguanta −0.3 V. Una batería al revés quema el TVS y el TPS2121. Usa un conector polarizado; si se quiere protección real, un PMOS en serie con la batería (§10.6 muestra otra opción con un diodo en GND).
