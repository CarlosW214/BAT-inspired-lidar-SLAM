# FPGA Gowin GW2AR-LV18QN88C8/I7 (la de la Tang Nano 20K)

QFN-88 de 10×10 mm con SDR SDRAM de 64 Mbit integrada. En LCSC es la **C380550**.

## Carpetas

| Carpeta | Contenido |
|---|---|
| `kicad/GW2AR.kicad_sym` | Símbolo corregido `GW2AR-LV18QN88C8_I7`, con dos unidades: A (E/S por banco) y B (alimentación) |
| `kicad/GW2AR.pretty/` | Huellas `GOWIN_QFN-88-1EP_10x10mm_P0.4mm_EP6.74x6.74mm`, con y sin vías térmicas. El símbolo usa por defecto la versión con vías |
| `kicad/generar_lib_gw2ar.py` | Script que regenera el símbolo y las huellas a partir de UG115 y UG229 |
| `kicad/original_LCSC/` | Lo que generó `easyeda2kicad` desde LCSC; se guarda solo como referencia |
| `docs_gowin/` | DS226E (datasheet en inglés), UG115 (pinout, xlsx/pdf), UG229 (encapsulado), UG206 (guía de esquemático) y DS226 en chino |
| `referencia_TangNano20K/` | Esquemáticos de la Tang Nano 20K, revisiones 3921 y 3923 (rev. 1.31, 2026-10-28), con sus notas de cambios |

Para usarla en KiCad, agrega la librería de símbolos `kicad/GW2AR.kicad_sym` y la de huellas `kicad/GW2AR.pretty`, las dos con el alias **GW2AR**.

## Verificación (2026-11-30)

**Pines.** Los 88 pines del símbolo de LCSC coinciden en número y nombre con la tabla oficial UG115-1.7E (columna QN88 [1], la variante con SDRAM). También coinciden con el IC1 del esquemático de la Tang Nano 20K 3923. La única diferencia está en el esquemático de Sipeed: rotula el pin 30 como "IOR14B" cuando es IOB14B, una errata solo de texto.

**Defectos del símbolo de LCSC que se corrigieron:**
- Los 89 pines eran tipo `unspecified`. Ahora las E/S son `bidirectional`, las alimentaciones `power_in` y EXTR/EPAD `passive`, así que el ERC detecta alimentaciones sin conectar.
- Nombraba VCCIOx donde el datasheet dice VCCOx.
- El pad central era un pin "EP" sin función. Ahora se llama EPAD (pin 89); Gowin recomienda conectarlo a GND.
- Medía 221 mm de alto y el enlace de Datasheet apuntaba a LCSC.

**Huella**, comparada con UG229-1.6E Fig. 4-1 (D=E=10, e=0.4, b=0.15/0.20/0.25, L=0.30/0.40/0.50, D2=E2=6.64/6.74/6.84):
- La de LCSC tenía la geometría correcta, pero:
  - Su courtyard (±5.00 mm) era más chico que los pads (±5.4 mm).
  - Llevaba pasta de soldadura en todo el pad central.
  - No tenía vías térmicas.
  - El pad no cubría el terminal cuando L es máximo.
- La nueva tiene pads de 0.20 × 0.875 mm entre 4.50 y 5.375 mm del centro (IPC-7351B nominal, mismo criterio que los QFN de 0.4 mm de KiCad) y deja 0.20 mm entre pads.
  - Pad central de 6.74 mm, con pasta en 9 ventanas (60–65 %) y 16 vías de 0.2 mm de taladro en la variante con vías.
  - Courtyard de ±5.63 mm.
  - Modelo 3D de KiCad `ArtInChip_QFN-88-1EP_10x10mm_P0.4mm_EP6.74x6.74mm` (mismo cuerpo).
  - Numeración antihoraria con el pin 1 arriba a la izquierda, igual que la Fig. 3-1.
- La huella oficial de KiCad para ArtInChip **no** sirve tal cual: sus pads miden 0.30 mm de ancho y apenas sobresalen 0.075 mm del cuerpo.

## Notas de diseño (UG115, hoja Power, y esquemático de la Tang Nano 20K)

- **VCC (núcleo):** 1.0 V (0.95–1.05 V), lo mismo que VCCPLLL1 y VCCPLLR1.
- **VCCX/VCCO2/VCCO6/VCCO7:** están unidos por dentro y alimentan la SDRAM. Deben ir a 3.3 V (3.135–3.6 V).
- **VCCO3 (banco 3):** también tiene que estar entre 3.135 y 3.6 V en esta variante con SDRAM.
- **Bancos 0, 1, 4 y 5:** sus VCCO pueden ir de 1.14 a 3.6 V. VCCX debe ser mayor o igual que cualquier VCCO.
- **EXTR (pin 47):** resistencia de 10 kΩ al 1 % a GND.
- **MODE0/MODE1 (pines 88/87) y RECONFIG_N (pin 9):** consulta la configuración en la Tang Nano. Allí MODE0/1 van con pull-down de 1 kΩ y comparten función con los botones, y la flash SPI va en MSPI (pines 59–62).
- **Vías térmicas:** son de 0.2 mm de taladro, igual que en la librería oficial de KiCad. Confirma que tu fabricante las acepta; si no, usa la variante sin vías y colócalas a mano.
