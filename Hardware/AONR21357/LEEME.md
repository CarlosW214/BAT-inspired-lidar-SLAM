# AOS AONR21357: MOSFET canal P de −30 V

MOSFET canal P para el interruptor de VBUS del controlador PD HUSB238_002DD (pin GATE, open-drain). En LCSC es la **C431196**.

| Parámetro | Valor |
|---|---|
| V_DS | −30 V |
| V_GS | ±25 V |
| R_DS(on) | < 7.8 mΩ a −10 V; < 12.3 mΩ a −4.5 V |
| V_GS(th) | −1.3 a −2.3 V |
| I_D | −34 A (T_C = 25 °C) |
| R_θJA | 55 °C/W en régimen permanente |

El encapsulado es DFN 3x3 EP.

## Carpetas

| Ruta | Contenido |
|---|---|
| `datasheet/AONR21357_AOS.pdf` | Datasheet de AOS, Rev. 2.1 (noviembre 2023), 6 páginas |
| `kicad/AONR21357.kicad_sym` | Símbolo con el gráfico de PMOS y diodo de cuerpo del AON6411 de la librería oficial `Transistor_FET`. G a la izquierda, S abajo, D arriba |
| `kicad/AONR21357.pretty/` | Huella `DFN-8_L3.0-W3.0-P0.65-BL`, tomada de LCSC |
| `kicad/AONR21357.3dshapes/` | Modelo 3D (`.wrl` y `.step`) |
| `kicad/original_LCSC/` | Salida sin tocar de `easyeda2kicad`; se guarda solo como referencia |

Las carpetas `kicad/AONR21357.*` las genera `../generar_libs_lcsc.py` con la opción `plantilla`. Para cambiarlas, edita el script y vuelve a correrlo. Se verifican con `../verificar_libs.py` (ERC sin violaciones).

## Uso en KiCad

1. **Una vez por PC:** en Preferencias > Configurar rutas, agrega la variable `BATSLAM_HW` con la ruta de la carpeta `Hardware` del repo.
2. Agrega `kicad/AONR21357.kicad_sym` como librería de símbolos y `kicad/AONR21357.pretty` como librería de huellas, las dos con el alias **AONR21357**.

## Pinout (datasheet, pág. 1)

| Pines | Nombre | En el símbolo |
|---|---|---|
| 1, 2, 3 | S | Abajo. El 1 es visible; el 2 y el 3 van apilados y ocultos |
| 4 | G | A la izquierda, tipo input |
| 5, 6, 7, 8 y 9 (pad expuesto) | D | Arriba. El 5 es visible; el resto va apilado y oculto |

## Huella

Es la de LCSC:

| Elemento | Medida |
|---|---|
| Pads de pines | 8 de 0.4 × 0.8 mm, a 0.65 mm de paso, en filas a ±1.5 mm |
| Pad expuesto | 2.4 × 2.1 mm, desplazado 0.35 mm hacia el lado del drenaje |
| Separación EP – pads de S y G | 0.4 mm |

El pad expuesto se une con los pads 5–8, que son el mismo nodo (D), como es normal en este encapsulado de AOS.

**No está comparada con el plano oficial de AOS.** El datasheet no trae el dibujo mecánico, y la página de encapsulados de aosmd.com solo lo entrega a través de un buscador en JavaScript. Antes de mandar a fabricar, conviene compararla con el plano "DFN 3x3 EP" de AOS.

## En el circuito del HUSB238

- Source a VBUS del conector y drain a la carga.
- Una resistencia gate-source y otra en serie con el pin GATE forman un divisor. Con 49.9 k (G–S) y 5.1 k (serie): V_GS = −0.91 · VBUS. A 15 V queda en −13.6 V; durante una sobretensión en VBUS fijada por el TVS a 22.8 V, en −20.7 V. Las dos dentro de ±25 V.
- La EVB de Hynetek usa 100 k (G–S) y 30 k (serie): V_GS = −0.77 · VBUS.
- Con la variante 002DD, el gate se activa desde el arranque: la carga recibe 5 V antes del contrato PD (ver `../HUSB238_002DD/LEEME.md`).
