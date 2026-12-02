# Flash SPI XTX XT25F64FWOIGT (configuración de la FPGA GW2AR-18)

NOR flash de 64 Mbit (8 MB) a 2.7–3.6 V, en encapsulado WSON-8 de 6×5 mm con pad expuesto. Es la misma flash que usa la Tang Nano 20K. En LCSC es la **C3202838**.

## Carpetas

| Ruta | Contenido |
|---|---|
| `datasheet/XT25F64F_C3202838.pdf` | Datasheet XT25F64F Rev 1.0 (dic-2021) |
| `kicad/XT25F64F.kicad_sym` | Símbolo `XT25F64FWOIGT`: pinout W25Q y pin 9 = EP |
| `kicad/XT25F64F.pretty/` | Huella `WSON-8-1EP_6x5mm_P1.27mm_EP3.4x4mm`, copia de la oficial de KiCad con modelo 3D |
| `kicad/generar_simbolo_xt25f64f.py` | Regenera el símbolo y la huella a partir de las librerías de KiCad 10 |
| `kicad/original_LCSC/` | Lo que genera `easyeda2kicad` desde LCSC; se guarda solo como referencia |

Para usarla en KiCad, agrega `kicad/XT25F64F.kicad_sym` como librería de símbolos y `kicad/XT25F64F.pretty` como librería de huellas, las dos con el alias **XT25F64F**. El símbolo apunta a `XT25F64F:WSON-8-1EP_6x5mm_P1.27mm_EP3.4x4mm`.

## Verificación contra el datasheet

- **Pinout** (sección 1.2): 1 CS#, 2 SO/IO1, 3 WP#/IO2, 4 VSS, 5 SI/IO0, 6 SCLK, 7 HOLD#/IO3, 8 VCC. Es idéntico al de la familia W25Q. Por eso el símbolo se copió del `Memory_Flash:W25Q32JVSS` de KiCad, con tipos de pin input/bidirectional/power_in.
- **Pad expuesto:** el datasheet no dice a qué se conecta. Se agregó el pin 9 "EP" (passive) para poder dejarlo flotante o llevarlo a GND, que es lo habitual en flashes SPI.
- **Encapsulado WSON8 6×5** (sección 9.3, valores nominales): D = 6.00, E = 5.00, e = 1.27, b = 0.40, L = 0.60, D2 = 3.40, E2 = 4.00 mm.

| Huella | Comparación con el datasheet |
|---|---|
| **`Package_SON:WSON-8-1EP_6x5mm_P1.27mm_EP3.4x4mm` (KiCad)** | **Coincide.** Pads de 0.5 × 0.775 mm a ±2.66 mm, que cubren el terminal (2.40–3.00 mm). EP de 3.4 × 4.0 mm. Pasta del EP en 4 ventanas. |
| `WSON-8-1EP_6x5mm_P1.27mm_EP3.4x4.3mm` (KiCad, Winbond) | El EP mide 4.3 mm, más que E2 máximo (4.1 mm). |
| `original_LCSC` | Tiene el mismo EP de 4.3 mm y los pines vienen como "unspecified". |

KiCad 10 no incluye el `.step` de la variante EP3.4x4mm. Por eso la copia local usa el de la variante EP3.4x4.3mm, que tiene el mismo cuerpo. Los pads son idénticos a los de la huella oficial.

## Conexión a la GW2AR-18 (QN88, modo MSPI)

| Flash | FPGA | Extra |
|---|---|---|
| CS# (1) | MCS_N, pin 60 | 4.7 kΩ a 3.3 V |
| SCLK (6) | MCLK, pin 59 | 1 kΩ a GND (UG206) |
| SI (5) | MO, pin 61 | |
| SO (2) | MI, pin 62 | |
| WP# (3), HOLD# (7) | — | 4.7 kΩ a 3.3 V |
| VCC (8) | +3V3 | 100 nF a GND |
| EP (9) | — | GND o flotante |

Además:
- **MODE0 (88) y MODE1 (87) a GND**, para el modo MSPI.
- **FASTRD_N (57) en alto**: la FPGA lee a menos de 30 MHz. La flash admite hasta 104–133 MHz según el comando (datasheet, sección 7.7).
