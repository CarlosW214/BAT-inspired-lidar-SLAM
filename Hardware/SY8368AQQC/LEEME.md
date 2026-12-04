# Silergy SY8368AQQC: buck síncrono de 8 A

Regulador reductor síncrono con entrada de 4–28 V, 8 A continuos y 16 A de pico. Trabaja a 800 kHz con VFB = 0.6 V ±1 %. Encapsulado QFN3x3-12 con pads irregulares. En LCSC es la **C207642**.

## Carpetas

| Ruta | Contenido |
|---|---|
| `datasheet/SY8368AQQC_C207642.pdf` | Datasheet SY8368A Rev. 0.9C (2019), 7 páginas |
| `datasheet/AN_SY8368A_Silergy.pdf` | Nota de aplicación completa, 12 páginas: cálculo de L, CIN, CVCC, CBS y layout |
| `kicad/SY8368AQQC.kicad_sym` | Símbolo propio, dispuesto como la Figura 1 del datasheet: IN, EN, ILMT y VCC a la izquierda; BS, LX, FB y PG a la derecha; GND abajo. Los pines repetidos (IN 4/5/6, GND 1/3) están apilados |
| `kicad/SY8368AQQC.pretty/` | Huella `QFN-12_L3.0-W3.0-P0.45-TL-EP` |
| `kicad/SY8368AQQC.3dshapes/` | Modelo 3D (`.wrl` y `.step`) |
| `kicad/original_LCSC/` | Salida sin tocar de `easyeda2kicad`; se guarda solo como referencia |

Las carpetas `kicad/SY8368AQQC.*` las genera `../generar_libs_lcsc.py`. Para cambiarlas, edita el script y vuelve a correrlo.

## Uso en KiCad

1. **Una vez por PC:** en Preferencias > Configurar rutas, agrega la variable `BATSLAM_HW` con la ruta de la carpeta `Hardware` del repo (en esta PC, `D:/Bat SLAM/Hardware`). La huella busca ahí el modelo 3D.
2. Agrega `kicad/SY8368AQQC.kicad_sym` como librería de símbolos y `kicad/SY8368AQQC.pretty` como librería de huellas, las dos con el alias **SY8368AQQC**.

## Verificación contra el datasheet

**Pinout** (página 2):

| Pin | Nombre | Tipo en el símbolo | Función |
|---|---|---|---|
| 1, 3 | GND | power_in | Tierra |
| 2 | LX | power_out | Nodo de conmutación, va al inductor |
| 4, 5, 6 | IN | power_in | Entrada; ≥ 10 µF cerámico a GND |
| 7 | BS | passive | Bootstrap; 0.1 µF a LX |
| 8 | VCC | power_out | Salida del LDO interno de 3.3 V; capacitor a GND |
| 9 | FB | input | Realimentación: VOUT = 0.6 × (1 + R1/R2) |
| 10 | ILMT | input | Límite de corriente: 8 A con GND, 12 A flotante, 16 A con alto |
| 11 | PG | open_collector | Power good, open-drain; necesita pull-up |
| 12 | EN | input | Habilitación; no dejar flotante |

**Huella** (página 6, "Recommended PCB layout"): KiCad no tiene una equivalente, porque los pads no son los de un QFN estándar. La de LCSC coincide con el plano:
- Extensión total de 3.400 × 3.075 mm.
- Fila superior de 6 pads de 0.25 × 0.60 mm a 0.45 mm de paso.
- IN (pines 4, 5, 6): 1.10 × 0.26 mm (dos pads) y 1.10 × 0.75 mm.
- GND (pines 1 y 3): polígonos de 1.95 × 0.70 mm y 1.95 × 0.75 mm.
- LX (pin 2): octágono de 1.10 × 0.85 mm.

## Diseño del riel de 5 V (2026-12-03)

Cadena de alimentación: VIN de USB-PD (hasta 20 V) → SY8368A a 5 V → LMR51430XFDDCR a 3.3 V.

**Carga estimada en 5 V:**

| Carga | Promedio | Pico |
|---|---|---|
| 15 × TFmini-S (≤ 140 mA promedio, 200 mA pico) | 2.10 A | 3.00 A |
| Riel de 3.3 V: STM32H7, FPGA, CAN, LEDs; 1 A estimado, η = 88 % | 0.75 A | 0.75 A |
| Transceptor CAN de 5 V y LEDs en 5 V | 0.12 A | 0.12 A |
| **Total** | **2.97 A** | **3.87 A** |

El diseño se hace para **I_OUT,MAX = 5 A**, que deja un 29 % de margen sobre el pico.

**Inductor.** Con la fórmula de la nota de aplicación (rizado del 40 %, VIN,MAX = 20 V, f_SW = 800 kHz) sale L = 2.34 µH, y se elige **2.2 µH**.

| VIN | ΔI_L | I_pico a 5 A | I_pico en el límite de valle de 8 A (f_min = 680 kHz) |
|---|---|---|---|
| 12 V | 1.66 A | 5.83 A | 9.95 A |
| 20 V | 2.13 A | 6.07 A | 10.51 A |

Requisitos:
- I_sat ≥ 11 A, para no saturar ni en cortocircuito con ILMT a GND.
- I_rms ≥ 6 A.
- DCR < 10 mΩ, que es lo que recomienda Silergy.

**Elegido:** TDK SPM10065VT-2R2M-D (LCSC C1015860): 4.6 mΩ, I_sat 20.7 A, I_rms 16.6 A, 10.5 × 10 mm.

**Resto de componentes:**

| Componente | Valor |
|---|---|
| ILMT | A GND (límite de valle de 8 A) |
| R1 / R2 | 100 k / 13.7 k (4.98 V) |
| C_VCC | 2.2 µF |
| C_BS | 100 nF |
| C_IN | 2 × 10 µF de 50 V X7R + 100 nF (corriente RMS de hasta 2.5 A) |
| C_OUT | ≈ 100 µF nominales, por ejemplo 4 × 22 µF de 16 V 1206 X5R |
| R_FF / C_FF | Huellas en paralelo con R1; poblar solo si hace falta mejorar la respuesta a escalones de carga |
| PG | Pull-up a 3.3 V |
| EN | Pull-down de 1 MΩ si lo controla un GPIO |
