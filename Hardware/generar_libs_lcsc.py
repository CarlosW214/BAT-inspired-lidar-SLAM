"""Convierte la salida de easyeda2kicad (kicad/original_LCSC/) en librerías KiCad utilizables.

Para cada IC de la tabla IC:
  - Símbolo: tipos eléctricos de pin según el datasheet (LCSC los deja todos "unspecified"),
    Footprint con el alias de la librería local, Datasheet, MPN y número LCSC.
  - Huella: copia de la de LCSC con el modelo 3D en <IC>/kicad/<IC>.3dshapes/ y la ruta
    ${BATSLAM_HW}/<IC>/kicad/<IC>.3dshapes/... en vez de la ruta absoluta D:/...
    BATSLAM_HW se define una vez por PC en KiCad: Preferencias > Configurar rutas,
    apuntando a la carpeta Hardware del repo.

Uso:  python generar_libs_lcsc.py            (desde la carpeta Hardware)
"""
import glob
import os
import re
import shutil
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
VAR = "BATSLAM_HW"
# librerías oficiales de KiCad (para símbolos con "plantilla")
KICAD_SYM = os.environ.get("KICAD_SYM", "C:/Program Files/KiCad/10.0/share/kicad/symbols")

IC = {
    "SY8368AQQC": dict(
        lcsc="C207642", fabricante="Silergy",
        datasheet="https://www.lcsc.com/datasheet/C207642.pdf",
        descripcion="Buck síncrono 4-28 V, 8 A continuos / 16 A pico, 800 kHz, VFB 0.6 V, QFN3x3-12",
        # Datasheet SY8368A Rev. 0.9C, tabla "Pin Description"
        pines={"1": "power_in", "2": "power_out", "3": "power_in", "4": "power_in",
               "5": "power_in", "6": "power_in", "7": "passive", "8": "power_out",
               "9": "input", "10": "input", "11": "open_collector", "12": "input"},
        # Símbolo propio (el de LCSC tenía los pines en orden numérico, sin agrupar).
        # Disposición como la Figura 1 del datasheet: entrada y control a la izquierda,
        # etapa de potencia y realimentación a la derecha, GND abajo.  Pines repetidos
        # apilados (KLC S4.3): uno visible y los demás ocultos y "passive".
        # (número, nombre, tipo, x, y, rotación, oculto)
        layout=dict(
            cuerpo=(-7.62, 7.62, 7.62, -7.62),
            pines=[
                ("4", "IN", "power_in", -10.16, 5.08, 0, False),
                ("5", "IN", "passive", -10.16, 5.08, 0, True),
                ("6", "IN", "passive", -10.16, 5.08, 0, True),
                ("12", "EN", "input", -10.16, 0, 0, False),
                ("10", "ILMT", "input", -10.16, -2.54, 0, False),
                ("8", "VCC", "power_out", -10.16, -5.08, 0, False),
                ("7", "BS", "passive", 10.16, 5.08, 180, False),
                ("2", "LX", "power_out", 10.16, 2.54, 180, False),
                ("9", "FB", "input", 10.16, -2.54, 180, False),
                ("11", "PG", "open_collector", 10.16, -5.08, 180, False),
                ("1", "GND", "power_in", 0, -10.16, 90, False),
                ("3", "GND", "passive", 0, -10.16, 90, True),
            ],
            keywords="buck step-down converter synchronous switching regulator 8A Silergy",
            fp_filtro="*QFN*12*3*3*P0.45*",
        ),
    ),
    "TPS2121RUXR": dict(
        lcsc="C485916", fabricante="Texas Instruments",
        datasheet="https://www.ti.com/lit/ds/symlink/tps2121.pdf",
        descripcion="Power MUX 2.8-22 V, 56 mOhm, 4.5 A, conmutación sin cortes, VQFN-HR-12 2x2.5",
        # Datasheet SLVSEA3F, "Pin Functions", columna TPS2121 VQFN-HR
        pines={"1": "power_out", "2": "power_in", "3": "input", "4": "input",
               "5": "input", "6": "input", "7": "power_in", "8": "power_out",
               "9": "open_collector", "10": "passive", "11": "passive", "12": "power_in"},
        # Disposición como el diagrama simplificado del datasheet (sección 1): fuente 1
        # arriba a la izquierda (IN1 con sus divisores PR1/OV1), fuente 2 abajo (IN2, CP2,
        # OV2); salida y pines de ajuste a la derecha; GND abajo.  OUT (1, 8) apilado.
        layout=dict(
            cuerpo=(-7.62, 10.16, 7.62, -10.16),
            pines=[
                ("7", "IN1", "power_in", -10.16, 7.62, 0, False),
                ("6", "PR1", "input", -10.16, 5.08, 0, False),
                ("5", "OV1", "input", -10.16, 2.54, 0, False),
                ("2", "IN2", "power_in", -10.16, -2.54, 0, False),
                ("3", "CP2", "input", -10.16, -5.08, 0, False),
                ("4", "OV2", "input", -10.16, -7.62, 0, False),
                ("1", "OUT", "power_out", 10.16, 7.62, 180, False),
                ("8", "OUT", "passive", 10.16, 7.62, 180, True),
                ("9", "ST", "open_collector", 10.16, 2.54, 180, False),
                ("11", "SS", "passive", 10.16, -2.54, 180, False),
                ("10", "ILM", "passive", 10.16, -5.08, 180, False),
                ("12", "GND", "power_in", 0, -12.7, 90, False),
            ],
            keywords="power mux multiplexer priority switchover ideal diode OR-ing load switch",
            fp_filtro="*VQFN*HR*12*2*2.5*P0.50*",
        ),
    ),
    "AONR21357": dict(
        lcsc="C431196", fabricante="Alpha & Omega Semiconductor",
        datasheet="https://www.aosmd.com/res/datasheets/AONR21357.pdf",
        descripcion="MOSFET canal P -30 V, -34 A, 7.8 mOhm @ -10 V / 12.3 mOhm @ -4.5 V, VGS ±25 V, DFN3x3 EP",
        # Datasheet AONR21357 Rev. 2.1 (nov 2023), pág. 1: S = 1-3, G = 4, D = 5-8 y el pad expuesto
        pines={"1": "passive", "2": "passive", "3": "passive", "4": "input",
               "5": "passive", "6": "passive", "7": "passive", "8": "passive", "9": "passive"},
        # Gráfico de PMOS con diodo de cuerpo copiado del AON6411 de la librería oficial
        # Transistor_FET (mismo fabricante); solo cambian los pines.  S abajo, D arriba,
        # G a la izquierda, como todos los MOSFET de KiCad.  S y D apilados (KLC S4.3).
        plantilla=("Transistor_FET", "AON6411"),
        layout=dict(
            pines=[
                ("1", "S", "passive", 2.54, -5.08, 90, False),
                ("2", "S", "passive", 2.54, -5.08, 90, True),
                ("3", "S", "passive", 2.54, -5.08, 90, True),
                ("4", "G", "input", -5.08, 0, 0, False),
                ("5", "D", "passive", 2.54, 5.08, 270, False),
                ("6", "D", "passive", 2.54, 5.08, 270, True),
                ("7", "D", "passive", 2.54, 5.08, 270, True),
                ("8", "D", "passive", 2.54, 5.08, 270, True),
                ("9", "D", "passive", 2.54, 5.08, 270, True),
            ],
            keywords="P-Channel MOSFET load switch USB PD VBUS",
            fp_filtro="*DFN*8*3*3*P0.65*",
        ),
    ),
}


def _prop(clave, valor, x, y, oculto, justif=None):
    j = f"\n\t\t\t\t(justify {justif})" if justif else ""
    h = "\n\t\t\t(hide yes)" if oculto else ""
    return (f'\t\t(property "{clave}" "{valor}"\n\t\t\t(at {x:g} {y:g} 0){h}\n'
            f'\t\t\t(effects\n\t\t\t\t(font\n\t\t\t\t\t(size 1.27 1.27)\n\t\t\t\t){j}\n\t\t\t)\n\t\t)\n')


def _pines(lista):
    s = ""
    for num, nom, tipo, x, y, rot, oculto in lista:
        h = "\n\t\t\t\t(hide yes)" if oculto else ""
        s += (f'\t\t\t(pin {tipo} line\n\t\t\t\t(at {x:g} {y:g} {rot})\n\t\t\t\t(length 2.54){h}\n'
              f'\t\t\t\t(name "{nom}"\n\t\t\t\t\t(effects\n\t\t\t\t\t\t(font\n\t\t\t\t\t\t\t(size 1.27 1.27)\n'
              f'\t\t\t\t\t\t)\n\t\t\t\t\t)\n\t\t\t\t)\n\t\t\t\t(number "{num}"\n\t\t\t\t\t(effects\n'
              f'\t\t\t\t\t\t(font\n\t\t\t\t\t\t\t(size 1.27 1.27)\n\t\t\t\t\t\t)\n\t\t\t\t\t)\n\t\t\t\t)\n\t\t\t)\n')
    return s


def _bloque(texto, i):
    """Índice del paréntesis que cierra el bloque que abre en texto[i]."""
    nivel = 0
    for j in range(i, len(texto)):
        nivel += {"(": 1, ")": -1}.get(texto[j], 0)
        if nivel == 0:
            return j
    raise ValueError("paréntesis sin cerrar")


def _chequear_pines(cfg):
    tipos = cfg["pines"]
    for num, _, tipo, *_r, oculto in cfg["layout"]["pines"]:
        assert oculto or tipos[num] == tipo, (num, tipo, tipos[num])
    assert sorted(p[0] for p in cfg["layout"]["pines"]) == sorted(tipos), "faltan o sobran pines"


def simbolo_plantilla(nombre, cfg, footprint):
    """Símbolo con el gráfico de un símbolo oficial de KiCad (cfg['plantilla'] = (lib, símbolo))
    y los pines de cfg['layout']['pines'].  Para transistores y otros con dibujo propio."""
    lib, base = cfg["plantilla"]
    lay = cfg["layout"]
    _chequear_pines(cfg)
    ruta = glob.glob(os.path.join(KICAD_SYM, f"{lib}.kicad_sym"))
    assert ruta, f"no encuentro {lib}.kicad_sym en {KICAD_SYM}"
    txt = open(ruta[0], encoding="utf-8").read()
    i = txt.index(f'\t(symbol "{base}"\n')
    sym = txt[i:_bloque(txt, i + 1) + 1]
    # quitar la unidad de pines de la plantilla y poner la nuestra
    k = sym.index(f'\t\t(symbol "{base}_1_1"')
    sym = sym[:k] + f'\t\t(symbol "{base}_1_1"\n' + _pines(lay["pines"]) + "\t\t)" + sym[_bloque(sym, k + 2) + 1:]
    sym = sym.replace(f'"{base}_', f'"{nombre}_').replace(f'(symbol "{base}"', f'(symbol "{nombre}"', 1)
    nuevos = {"Value": nombre, "Footprint": footprint, "Datasheet": cfg["datasheet"],
              "Description": cfg["descripcion"], "ki_keywords": lay["keywords"],
              "ki_fp_filters": lay["fp_filtro"]}
    for clave, valor in nuevos.items():
        sym, n = re.subn(r'(\(property "%s" ")[^"]*(")' % clave,
                         lambda mm: mm.group(1) + valor + mm.group(2), sym, count=1)
        assert n == 1, (nombre, clave)
    j = sym.index(f'\t\t(symbol "{nombre}_0_1"')
    extra = "".join(_prop(c, v, 0, 0, True) for c, v in
                    {"Manufacturer": cfg["fabricante"], "MPN": nombre, "LCSC": cfg["lcsc"]}.items())
    sym = sym[:j] + extra + sym[j:]
    return (f'(kicad_symbol_lib\n\t(version 20251024)\n\t(generator "generar_libs_lcsc")\n'
            f'\t(generator_version "1.0")\n{sym}\n)\n')


def simbolo_propio(nombre, cfg, footprint):
    """Símbolo KiCad 10 a partir de la tabla cfg['layout'] (formato del LMR51430 oficial)."""
    lay = cfg["layout"]
    x0, y0, x1, y1 = lay["cuerpo"]
    # coherencia con la tabla de tipos: el pin visible lleva el tipo del datasheet
    _chequear_pines(cfg)

    s = f'\t(symbol "{nombre}"\n\t\t(exclude_from_sim no)\n\t\t(in_bom yes)\n\t\t(on_board yes)\n'
    s += _prop("Reference", "U", x0, y0 + 1.27, False, "left")
    s += _prop("Value", nombre, 1.27, y0 + 1.27, False, "left")
    s += _prop("Footprint", footprint, 1.27, y1 - 5.08, True, "left")
    s += _prop("Datasheet", cfg["datasheet"], 1.27, y1 - 7.62, True, "left")
    s += _prop("Description", cfg["descripcion"], 0, 0, True)
    s += _prop("ki_keywords", lay["keywords"], 0, 0, True)
    s += _prop("ki_fp_filters", lay["fp_filtro"], 0, 0, True)
    for clave, valor in {"Manufacturer": cfg["fabricante"], "MPN": nombre, "LCSC": cfg["lcsc"]}.items():
        s += _prop(clave, valor, 0, 0, True)
    s += (f'\t\t(symbol "{nombre}_0_1"\n\t\t\t(rectangle\n\t\t\t\t(start {x0:g} {y0:g})\n'
          f'\t\t\t\t(end {x1:g} {y1:g})\n\t\t\t\t(stroke\n\t\t\t\t\t(width 0.254)\n'
          f'\t\t\t\t\t(type default)\n\t\t\t\t)\n\t\t\t\t(fill\n\t\t\t\t\t(type background)\n'
          f'\t\t\t\t)\n\t\t\t)\n\t\t)\n')
    s += f'\t\t(symbol "{nombre}_1_1"\n' + _pines(lay["pines"])
    s += "\t\t)\n\t\t(embedded_fonts no)\n\t)\n"
    return (f'(kicad_symbol_lib\n\t(version 20251024)\n\t(generator "generar_libs_lcsc")\n'
            f'\t(generator_version "1.0")\n{s})\n')


def generar(nombre, cfg):
    base = os.path.join(AQUI, nombre, "kicad")
    orig = os.path.join(base, "original_LCSC")
    sym_o = glob.glob(os.path.join(orig, "*.kicad_sym"))[0]
    fp_o = glob.glob(os.path.join(orig, "*.pretty", "*.kicad_mod"))[0]
    huella = os.path.splitext(os.path.basename(fp_o))[0]

    # --- Huella y modelo 3D ---
    dir_3d = os.path.join(base, f"{nombre}.3dshapes")
    os.makedirs(dir_3d, exist_ok=True)
    for f in glob.glob(os.path.join(orig, "*.3dshapes", "*")):
        shutil.copy2(f, dir_3d)
    fp = open(fp_o, encoding="utf-8").read()
    m = re.search(r'\(model "([^"]*)"', fp)
    assert m, f"{fp_o} no tiene modelo 3D"
    modelo = os.path.basename(m.group(1))
    assert os.path.exists(os.path.join(dir_3d, modelo)), modelo
    fp = fp.replace(m.group(0), f'(model "${{{VAR}}}/{nombre}/kicad/{nombre}.3dshapes/{modelo}"')
    dir_pretty = os.path.join(base, f"{nombre}.pretty")
    os.makedirs(dir_pretty, exist_ok=True)
    open(os.path.join(dir_pretty, f"{huella}.kicad_mod"), "w", encoding="utf-8").write(fp)

    # --- Símbolo ---
    if "layout" in cfg:
        hacer = simbolo_plantilla if "plantilla" in cfg else simbolo_propio
        sym = hacer(nombre, cfg, f"{nombre}:{huella}")
        open(os.path.join(base, f"{nombre}.kicad_sym"), "w", encoding="utf-8").write(sym)
        print(f"{nombre}: símbolo propio ({len(cfg['layout']['pines'])} pines), "
              f"huella {nombre}:{huella}, modelo {modelo}")
        return
    sym = open(sym_o, encoding="utf-8").read()
    n_pines = 0
    for num, tipo in cfg["pines"].items():
        # (pin unspecified line ... (number "N" ...)  ->  (pin <tipo> line ...
        patron = re.compile(r'\(pin unspecified (line(?:(?!\(pin ).)*?\(number "%s")' % num, re.S)
        sym, n = patron.subn(rf"(pin {tipo} \1", sym)
        assert n == 1, (nombre, num, n)
        n_pines += n
    assert "(pin unspecified" not in sym, f"{nombre}: quedan pines sin tipo"

    props = {"Footprint": f"{nombre}:{huella}", "Datasheet": cfg["datasheet"]}
    for clave, valor in props.items():
        sym, n = re.subn(r'(\(property\s+"%s"\s+")[^"]*(")' % clave,
                         lambda mm: mm.group(1) + valor + mm.group(2), sym, count=1)
        assert n == 1, (nombre, clave)

    # propiedades nuevas, ocultas, clonadas de la de Datasheet
    i = re.search(r'\(property\s+"Datasheet"', sym).start()
    nivel, j = 0, i
    while True:
        nivel += {"(": 1, ")": -1}.get(sym[j], 0)
        if nivel == 0:
            break
        j += 1
    plantilla = sym[i:j + 1]
    if "hide" not in plantilla:
        plantilla = plantilla.replace("(effects", "(effects hide", 1) if "(effects" in plantilla else plantilla
    nuevas = ""
    for clave, valor in {"Description": cfg["descripcion"], "Manufacturer": cfg["fabricante"],
                         "MPN": nombre, "LCSC": cfg["lcsc"]}.items():
        if re.search(r'\(property\s+"%s"' % clave, sym):
            sym = re.sub(r'(\(property\s+"%s"\s+")[^"]*(")' % clave,
                         lambda mm: mm.group(1) + valor + mm.group(2), sym, count=1)
            continue
        nuevas += "\n    " + re.sub(r'\(property\s+"Datasheet"\s+"[^"]*"',
                                     f'(property "{clave}" "{valor}"', plantilla, count=1)
    sym = sym[:j + 1] + nuevas + sym[j + 1:]
    open(os.path.join(base, f"{nombre}.kicad_sym"), "w", encoding="utf-8").write(sym)
    print(f"{nombre}: {n_pines} pines tipados, huella {nombre}:{huella}, modelo {modelo}")


if __name__ == "__main__":
    for nombre, cfg in IC.items():
        generar(nombre, cfg)
    sys.exit(0)
