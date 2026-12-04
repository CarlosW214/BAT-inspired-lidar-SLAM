# Hynetek HUSB238_002DD: controlador USB-PD sink

Controlador USB-PD sink, PD 3.0, hasta 20 V / 100 W, en encapsulado DFN-10L de 3 × 3 mm. En LCSC es la **C7471904**. Reemplaza al AP33772S, que no tiene stock.

## Documentos (`datasheet/`)

| Archivo | Qué es |
|---|---|
| `HUSB238_DataSheet_EN_Rev2.0.pdf` | Datasheet completo en inglés, Rev. 2.0 (01/2021), 15 páginas. Es la revisión en inglés más reciente que circula completa |
| `HUSB238_DataSheet_CN_Rev2.5.pdf` | Datasheet completo en chino, Rev. 2.5 (04/2023), 17 páginas. Es el de LCSC y la revisión vigente |
| `HUSB238_DataSheet_EN_Rev2.5_solo_pag1.pdf` | Página 1 de la Rev. 2.5 en inglés; es lo único que Hynetek publica sin registro |
| `HUSB238_Register_Information_Rev1.1.pdf` | Mapa de registros I2C (dirección 0x08) |
| `EVB_HUSB238_002DD_User_Guide_RD-2010_Rev1.1.pdf` | Guía de la placa de evaluación de esta misma variante: esquemático, BOM y layout |
| `HUSB238_MP2651_Reference_Design_RD-2008_Rev1.0.pdf` | Diseño de referencia de Hynetek con un cargador de baterías |

Fuente oficial: https://en.hynetek.com/2421.html

## Diferencias entre la Rev. 2.0 (inglés) y la Rev. 2.5 (chino)

- **Encapsulado:** sin cambios que afecten la huella. La 2.5 solo estrecha la tolerancia del cuerpo (D y E de 2.924 a 3.076 mm, antes 2.9 a 3.1) y quita la cota k. D1 = 1.6–1.8, E1 = 2.3–2.5, b = 0.2–0.3, e = 0.5 y L = 0.324–0.476 mm se mantienen.
- **Guía de pedido:** la 2.5 agrega la variante 005DD, la 006DD y la columna **GATE_ON_TIME**.
  - **002DD:** el gate se activa "During POR". El PMOS de VBUS conduce desde el arranque, así que la carga recibe 5 V antes de que se negocie el contrato PD y luego sube al voltaje pedido.
  - **006DD:** el gate se activa "During Contract", es decir, solo después de negociar.
- **Resto de la 002DD:** sin SOP', OTP de 150 °C / 130 °C y, si el cargador no ofrece el voltaje pedido, toma el siguiente PDO más bajo ("Next PDO").

## Configuración sin MCU (tabla 5 del datasheet)

**Voltaje, con R_VSET:**

| R_VSET | Voltaje pedido |
|---|---|
| 0 Ω | 5 V |
| 6.04 k | 9 V |
| 10 k | 12 V |
| 14 k | 15 V |
| 17.8 k | 18 V |
| Abierto | 20 V |

**Corriente, con R_ISET:** de fábrica pide 3.25 A. Según la guía de la EVB, con un cable sin eMarker el cargador solo ofrece 3 A y el contrato falla; para evitarlo, R_ISET ≤ 22 k (3 A).

## Protección del conector USB-C (TVS)

En VBUS, la pieza que menos voltaje aguanta es el **TPS2121**: 24 V de máximo absoluto y 22 V recomendados. El VIN del HUSB238 aguanta 30 V; el AONR21357, 30 V entre drain y source y ±25 V en el gate. Los CC del HUSB238 aguantan 25 V para sobrevivir un corto con VBUS en el conector. D+ y D− aguantan 12 V.

La EVB de Hynetek (RD-2010, pág. 13) deja sin montar cuatro TVS en SOD-323 (ZD1–ZD4) en CC1, CC2, D+ y D−, con 330 pF en cada CC. En VBUS no pone nada.

| Línea | Pieza | LCSC | Datos | KiCad |
|---|---|---|---|---|
| VBUS (del lado del conector, antes del PMOS) | TI **TVS1800DRVR** | C2649846 | 18 V de trabajo, conduce desde 21.3 V, fija a 22.8 V con 40 A (8/20 µs), 116 pF, WSON-6 de 2 × 2 mm | `Power_Protection:TVS1800DRV` (KiCad lo trae) |
| CC1 y CC2, uno por línea | Nexperia **PESD24VS1UA,115** | C552476 | Unidireccional, 24 V de trabajo, conduce desde 26.5 V, SOD-323 | `Device:D_TVS` con `Diode_SMD:D_SOD-323` |
| D+ y D− | Ninguna: dejar los pines sin conectar al conector | — | Solo sirven para el modo de respaldo BC1.2/Apple sin PD, que da 5 V y no le sirve a este diseño | — |

Stock en LCSC al 2026-12-03: TVS1800DRVR, 4,727 piezas a 0.51 USD; PESD24VS1UA, 145,820 piezas a 0.035 USD.

**Por qué esas piezas:**

- **El TVS1800 obliga a pedir 15 V o menos** (R_VSET = 14 k). Es un TVS de "flat-clamp": a plena corriente de sobretensión deja VBUS por debajo de los 24 V del TPS2121.
  - Con 18 o 20 V de contrato conduciría en operación normal.
  - El modelo de 22 V (TVS2200) fija a unos 27.7 V, por encima de lo que aguanta el TPS2121.
  - Un SMBJ18A común (600 W) fija a unos 29 V con su corriente de pico. Solo sirve contra ESD, no contra sobretensiones con energía.
- **En CC no conviene un TVS de 5 V.** Si un cable o conector defectuoso pone VBUS en un CC, ese TVS conduciría y se quemaría, y el HUSB238 ya está hecho para aguantar ese caso. El de 24 V no conduce con 15–20 V y recorta igual las descargas de ESD.
- **La capacitancia del PESD24VS1UA no está verificada**: Nexperia bloqueó la descarga del datasheet. USB-PD pide que la capacitancia de cada CC del receptor esté entre 200 y 600 pF. Con los 330 pF de la EVB más el TVS se debe quedar dentro; confírmalo con el datasheet.
- **Colocación:** los TVS van junto al conector, con su GND directo al plano y antes de cualquier otra pieza en la pista.
