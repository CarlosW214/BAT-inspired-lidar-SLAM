"""Genera XT25F64F.kicad_sym a partir del símbolo W25Q32JVSS de la librería oficial de KiCad.

El XT25F64F (XTX) tiene el mismo pinout que la familia W25Q de Winbond (datasheet XT25F64F
Rev 1.0, sección 1.2). Se copia el símbolo de KiCad y se cambian nombre y propiedades, y se
agrega el pin 9 (EP) para que el pad expuesto del WSON-8 tenga net en el PCB.

Uso:  python generar_simbolo_xt25f64f.py ["C:/Program Files/KiCad/10.0"]
"""
import os
import re
import sys

KICAD = sys.argv[1] if len(sys.argv) > 1 else "C:/Program Files/KiCad/10.0"
ORIGEN = os.path.join(KICAD, "share/kicad/symbols/Memory_Flash.kicad_sym")
DESTINO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "XT25F64F.kicad_sym")
BASE, NUEVO = "W25Q32JVSS", "XT25F64FWOIGT"

# Huella: la de KiCad Package_SON:WSON-8-1EP_6x5mm_P1.27mm_EP3.4x4mm coincide con el plano del
# datasheet (D=6, E=5, e=1.27, b=0.40, L=0.60, D2=3.40, E2=4.00), pero KiCad 10 no trae su .step.
# Se copia a la librería local XT25F64F.pretty y se le asigna el modelo 3D de la variante
# EP3.4x4.3mm, que tiene el mismo cuerpo de 6x5x0.75 mm (solo cambia el pad inferior).
HUELLA = "WSON-8-1EP_6x5mm_P1.27mm_EP3.4x4mm"
MODELO_3D = "${KICAD10_3DMODEL_DIR}/Package_SON.3dshapes/WSON-8-1EP_6x5mm_P1.27mm_EP3.4x4.3mm.step"
DIR_PRETTY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "XT25F64F.pretty")

PROPS = {
    "Value": NUEVO,
    "Footprint": f"XT25F64F:{HUELLA}",
    "Datasheet": "https://www.lcsc.com/datasheet/lcsc_datasheet_2207051830_XTX-XT25F64FWOIGT_C3202838.pdf",
    "Description": "64Mbit / 8MiB Serial Flash Memory, Standard/Dual/Quad SPI, 2.7-3.6V, "
                   "WSON-8 6x5mm (EP 3.4x4.0), XTX. El datasheet no especifica el EP: dejar "
                   "flotante o conectar a GND",
    "ki_keywords": "flash memory SPI XTX XT25F64F",
    "ki_fp_filters": "WSON*1EP*6x5mm*P1.27mm*",
}
EXTRA = {"Manufacturer": "XTX", "MPN": NUEVO, "LCSC": "C3202838"}


def bloque(texto, inicio):
    """Devuelve la s-expresión balanceada que empieza en `inicio`."""
    nivel = 0
    for j in range(inicio, len(texto)):
        if texto[j] == "(":
            nivel += 1
        elif texto[j] == ")":
            nivel -= 1
            if nivel == 0:
                return texto[inicio:j + 1]
    raise ValueError("s-expresión sin cerrar")


def main():
    lib = open(ORIGEN, encoding="utf-8").read()
    i = lib.find(f'(symbol "{BASE}"')
    if i < 0:
        sys.exit(f"No encontré {BASE} en {ORIGEN}")
    sim = bloque(lib, i)
    if "(extends" in sim:
        sys.exit(f"{BASE} es un símbolo derivado; hay que copiar también el padre")

    sim = sim.replace(f'"{BASE}', f'"{NUEVO}')       # nombre y sub-unidades (_0_1, _1_1)

    for nombre, valor in PROPS.items():
        patron = re.compile(r'(\(property "%s" ")[^"]*(")' % re.escape(nombre))
        sim, n = patron.subn(lambda m: m.group(1) + valor.replace("\\", "\\\\") + m.group(2), sim, count=1)
        if n != 1:
            sys.exit(f"Falta la propiedad {nombre}")

    # Propiedades nuevas, ocultas: se clonan del bloque de Footprint (que ya va oculto)
    j = sim.find('(property "Footprint"')
    plantilla = bloque(sim, j)
    sangria = re.search(r"\n(\s*)\(property \"Footprint\"", sim).group(1)
    nuevas = ""
    for nombre, valor in EXTRA.items():
        nuevas += "\n" + sangria + re.sub(r'\(property "Footprint" "[^"]*"',
                                          f'(property "{nombre}" "{valor}"', plantilla, count=1)
    fin_props = j + len(plantilla)
    sim = sim[:fin_props] + nuevas + sim[fin_props:]

    # Pin 9 = pad expuesto: se clona el pin GND (4) y se mueve a x = 2.54
    m = re.search(r'\n(\s*)\(pin power_in line\s*\(at 0 -12\.7 90\)', sim)
    k = m.start() + 1
    pin_gnd = bloque(sim, sim.find("(pin", k))
    assert '(number "4"' in pin_gnd, pin_gnd
    pin_ep = (pin_gnd.replace("(pin power_in", "(pin passive")
              .replace("(at 0 -12.7 90)", "(at 2.54 -12.7 90)")
              .replace('(name "GND"', '(name "EP"')
              .replace('(number "4"', '(number "9"'))
    fin_pin = sim.find("(pin", k) + len(pin_gnd)
    sim = sim[:fin_pin] + "\n" + m.group(1) + pin_ep + sim[fin_pin:]

    cab = re.match(r"\(kicad_symbol_lib\s*\(version (\d+)\)", lib).group(1)
    salida = (f"(kicad_symbol_lib\n\t(version {cab})\n\t(generator \"generar_simbolo_xt25f64f\")\n"
              f"\t(generator_version \"1.0\")\n\t{sim}\n)\n")
    open(DESTINO, "w", encoding="utf-8").write(salida)
    print("Escrito", DESTINO)

    # Huella local: copia de la de KiCad con el modelo 3D disponible
    fp = open(os.path.join(KICAD, f"share/kicad/footprints/Package_SON.pretty/{HUELLA}.kicad_mod"),
              encoding="utf-8").read()
    fp, n = re.subn(r'\(model "[^"]*"', f'(model "{MODELO_3D}"', fp, count=1)
    assert n == 1, "la huella original no tiene modelo 3D"
    fp = re.sub(r'\(descr "([^"]*)"',
                lambda m: '(descr "' + m.group(1) + ' - copia local para XT25F64FWOIGT (XTX), '
                          'modelo 3D de la variante EP3.4x4.3mm (mismo cuerpo)"', fp, count=1)
    os.makedirs(DIR_PRETTY, exist_ok=True)
    ruta_fp = os.path.join(DIR_PRETTY, f"{HUELLA}.kicad_mod")
    open(ruta_fp, "w", encoding="utf-8").write(fp)
    print("Escrito", ruta_fp)


if __name__ == "__main__":
    main()
