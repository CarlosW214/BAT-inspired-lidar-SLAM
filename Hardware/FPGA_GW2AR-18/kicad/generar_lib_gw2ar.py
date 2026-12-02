"""Genera símbolo y huellas KiCad del GW2AR-LV18QN88C8/I7 a partir de los documentos oficiales de Gowin.

Fuentes:
  - UG115-1.7E (GW2AR-18 Pinout, xlsx): nombre, banco y número de cada pin, columna QN88[1] (SDRAM embebida).
  - UG229-1.6E Fig. 4-1: cotas del encapsulado QN88 (D=E=10, e=0.4, b=0.15/0.20/0.25, L=0.30/0.40/0.50, D2=E2=6.64/6.74/6.84).
  - Huella oficial KiCad ArtInChip_QFN-88-1EP_10x10mm_P0.4mm_EP6.74x6.74mm(_ThermalVias): mismo cuerpo y mismo EP;
    se reutilizan EP, ventanas de pasta, vías térmicas, contorno Fab y modelo 3D. Los 88 pads se recalculan para Gowin.

Uso: python generar_lib_gw2ar.py <carpeta FPGA_GW2AR-18>
"""
import re, sys, os, openpyxl

BASE = sys.argv[1]
XLSX = os.path.join(BASE, "docs_gowin", "UG115-1.7E_GW2AR-18 Pinout.xlsx")
OUT = os.path.join(BASE, "kicad")
KICAD_FP = r"C:\Program Files\KiCad\10.0\share\kicad\footprints\Package_DFN_QFN.pretty"
LIB = "GW2AR"
SYM = "GW2AR-LV18QN88C8_I7"
FP = "GOWIN_QFN-88-1EP_10x10mm_P0.4mm_EP6.74x6.74mm"
FP_DEF = FP + "_ThermalVias"

# ---------------------------------------------------------------- pines (UG115)
wb = openpyxl.load_workbook(XLSX, data_only=True)
filas = list(wb["Pin List"].iter_rows(values_only=True))
h = next(i for i, r in enumerate(filas) if r and r[0] == "Pin Name")
col, cbank = filas[h].index("QN88[1]"), filas[h].index("BANK")
pines = {}
for r in filas[h + 1:]:
    try:
        n = int(r[col])
    except (TypeError, ValueError):
        continue
    nombre = re.sub(r"\s+", "", str(r[0]))
    banco = r[cbank] if isinstance(r[cbank], int) else None
    pines[n] = (nombre, banco)
assert sorted(pines) == list(range(1, 89)), "UG115 no da 88 pines para QN88"
pines[89] = ("EPAD", None)  # pad expuesto: Gowin recomienda conectarlo a GND (UG115, hoja Power)


def tipo(nombre):
    if nombre.startswith("IO"):
        return "bidirectional"
    if nombre in ("EXTR", "EPAD"):
        return "passive"
    if nombre.startswith(("VCC", "VSS")):
        return "power_in"
    raise ValueError(nombre)


io = {}
for n, (nom, b) in pines.items():
    if nom.startswith("IO"):
        io.setdefault(b, []).append(n)
for b in io:
    io[b].sort()
assert sum(len(v) for v in io.values()) == 66

G = 2.54
F = '(effects (font (size 1.27 1.27)))'


def pin(n, x, y, ang):
    nom = pines[n][0]
    return (f'\t\t\t(pin {tipo(nom)} line (at {x:g} {y:g} {ang}) (length 2.54)\n'
            f'\t\t\t\t(name "{nom}" {F})\n\t\t\t\t(number "{n}" {F})\n\t\t\t)\n')


def texto(t, x, y, just):
    return f'\t\t\t(text "{t}" (at {x:g} {y:g} 0) (effects (font (size 1.27 1.27)) (justify {just})))\n'


usados = []

# Unidad 1: E/S por banco. Izquierda = lado izquierdo físico + inferior; derecha = superior + derecho.
VCCO = {0: "VCCO0", 1: "VCCO1", 2: "VCCX", 3: "VCCO3", 4: "VCCO4", 5: "VCCO5", 6: "VCCX", 7: "VCCX"}
EXTRA = {2: " JTAG", 3: " CONFIG"}
izq, der = [7, 2, 6, 5, 4], [0, 1, 3]


def columna(bancos):
    filas = []
    for b in bancos:
        filas.append(("txt", f"BANK{b}{EXTRA.get(b, '')} ({VCCO[b]})"))
        filas += [("pin", n) for n in io[b]]
    return filas


ci, cd = columna(izq), columna(der)
nf = max(len(ci), len(cd))
W1 = 25.4
ytop = (nf - 1) / 2 * G
u1 = f'\t\t(symbol "{SYM}_1_1"\n\t\t\t(unit_name "E/S")\n'
u1 += (f'\t\t\t(rectangle (start {-W1:g} {ytop + G:g}) (end {W1:g} {-(ytop + G):g})\n'
       f'\t\t\t\t(stroke (width 0.254) (type default)) (fill (type background)))\n')
for lado, filas in ((-1, ci), (1, cd)):
    for k, (kind, v) in enumerate(filas):
        y = round(ytop - k * G, 3)
        if kind == "txt":
            u1 += texto(v, lado * (W1 - 1.27), y, "left" if lado < 0 else "right")
        else:
            u1 += pin(v, lado * (W1 + G), y, 0 if lado < 0 else 180)
            usados.append(v)
u1 += "\t\t)\n"
alto1 = 2 * (ytop + G)

# Unidad 2: alimentación. Izquierda: núcleo/PLL, VCCX, VCCO; derecha: EXTR; abajo: VSS + EPAD.
P = lambda nom: sorted(n for n, (x, _) in pines.items() if x == nom)
grupos = [P("VCC") + P("VCCPLLL1") + P("VCCPLLR1"),
          P("VCCX/VCCO2/VCCO6/VCCO7"),
          P("VCCO0") + P("VCCO1") + P("VCCO3") + P("VCCO4") + P("VCCO5")]
filas_izq = []
for i, g in enumerate(grupos):
    if i:
        filas_izq.append(None)
    filas_izq += g
abajo = P("VSS") + [89]
W2 = 17.78
y0 = (len(filas_izq) - 1) / 2 * G
ybot = -(y0 + 2 * G)
u2 = f'\t\t(symbol "{SYM}_2_1"\n\t\t\t(unit_name "Alimentación")\n'
u2 += (f'\t\t\t(rectangle (start {-W2:g} {y0 + G:g}) (end {W2:g} {ybot:g})\n'
       f'\t\t\t\t(stroke (width 0.254) (type default)) (fill (type background)))\n')
for k, n in enumerate(filas_izq):
    if n is not None:
        u2 += pin(n, -(W2 + G), round(y0 - k * G, 3), 0)
        usados.append(n)
u2 += pin(47, W2 + G, round(y0, 3), 180); usados.append(47)
x0 = -(len(abajo) - 1) / 2 * G
for k, n in enumerate(abajo):
    u2 += pin(n, round(x0 + k * G, 3), ybot - G, 90)
    usados.append(n)
u2 += "\t\t)\n"
assert sorted(usados) == list(range(1, 90)), "faltan o sobran pines en el símbolo"


def prop(k, v, x, y, oculto=False, just=None):
    e = '(effects (font (size 1.27 1.27))' + (f' (justify {just})' if just else '') + (' (hide yes)' if oculto else '') + ')'
    return f'\t\t(property "{k}" "{v}" (at {x:g} {y:g} 0) {e})\n'


desc = ("FPGA Gowin Arora GW2AR-18 (20736 LUT4) con SDR SDRAM de 64 Mbit integrada, QFN-88 10x10 mm paso 0.4 mm. "
        "VCC 1.0 V (0.95-1.05); VCCX/VCCO2/6/7 (unidos internamente) y VCCO3 3.3 V (3.135-3.6) porque alimentan la SDRAM; "
        "EPAD a GND recomendado; EXTR: 10k 1% a GND. Pines segun UG115-1.7E.")
yt = alto1 / 2
sym = '(kicad_symbol_lib\n\t(version 20241209)\n\t(generator "bat_slam_generar_lib_gw2ar")\n\t(generator_version "1.0")\n'
sym += f'\t(symbol "{SYM}"\n\t\t(pin_names (offset 0.508))\n\t\t(exclude_from_sim no)\n\t\t(in_bom yes)\n\t\t(on_board yes)\n'
sym += prop("Reference", "U", -W1, yt + 1.27, just="left")
sym += prop("Value", "GW2AR-LV18QN88C8/I7", -W1, -yt - 1.27, just="left")
sym += prop("Footprint", f"{LIB}:{FP_DEF}", 0, -yt - 3.81, True)
sym += prop("Datasheet", "https://www.gowinsemi.com/en/document/main/database/1846/", 0, -yt - 6.35, True)
sym += prop("Description", desc, 0, -yt - 8.89, True)
sym += prop("Manufacturer", "GOWIN Semiconductor", 0, -yt - 11.43, True)
sym += prop("MPN", "GW2AR-LV18QN88C8/I7", 0, -yt - 13.97, True)
sym += prop("LCSC", "C380550", 0, -yt - 16.51, True)
sym += prop("ki_keywords", "FPGA Gowin Arora GW2AR GW2AR-18 SDRAM Tang Nano 20K", 0, 0, True)
sym += prop("ki_fp_filters", "*QFN*88*1EP*10x10mm*P0.4mm*", 0, 0, True)
sym += u1 + u2
sym += '\t)\n)\n'
with open(os.path.join(OUT, f"{LIB}.kicad_sym"), "w", encoding="utf-8", newline="\n") as f:
    f.write(sym)

# ---------------------------------------------------------------- huellas
# Pads IPC-7351B nominal (mismo criterio que los QFN 0.4 mm de la librería KiCad):
# extremo exterior = borde del cuerpo + 0.375, extremo interior = borde - Lmax (0.50) -> largo 0.875, centro 4.9375.
# Ancho 0.20 (= b nominal; deja 0.20 mm de separación entre pads a paso 0.4).
BORDE, LMAX, PUNTA = 5.0, 0.50, 0.375
LARGO = LMAX + PUNTA
CENTRO = BORDE - LMAX + LARGO / 2
ANCHO = 0.20
CRT = round(BORDE + PUNTA + 0.25 + 0.005, 2)   # courtyard: punta del pad + 0.25 mm


def bloques(t):
    """Divide el cuerpo de (footprint ...) en elementos de primer nivel."""
    i0 = t.index("(", 1)
    out, prof, ini = [], 0, None
    for i in range(i0, len(t)):
        c = t[i]
        if c == "(":
            if prof == 0:
                ini = i
            prof += 1
        elif c == ")":
            prof -= 1
            if prof == 0:
                out.append(t[ini:i + 1])
            if prof < 0:
                break
    return t[:i0], out


def huella(origen, nombre, descr):
    t = open(os.path.join(KICAD_FP, origen + ".kicad_mod"), encoding="utf-8").read()
    t = re.sub(r'\s*\(uuid "[^"]*"\)', "", t)
    cab, els = bloques(t)
    cab = cab.replace(origen, nombre)
    nuevos = []
    for e in els:
        if e.startswith("(descr"):
            e = f'(descr "{descr}")'
        elif e.startswith("(tags"):
            e = '(tags "QFN NoLead Gowin GW2AR QN88")'
        elif e.startswith('(property "Reference"'):
            e = re.sub(r"\(at [-\d.]+ [-\d.]+( [-\d.]+)?\)", f"(at 0 {-(CRT + 1):g} 0)", e, count=1)
        elif e.startswith('(property "Value"'):
            e = e.replace(origen, nombre)
            e = re.sub(r"\(at [-\d.]+ [-\d.]+( [-\d.]+)?\)", f"(at 0 {CRT + 1:g} 0)", e, count=1)
        elif '"F.CrtYd"' in e:
            continue
        elif e.startswith("(fp_poly") and '"F.SilkS"' in e:
            continue   # marcador de pin 1 original: queda pegado a los pads nuevos, se reemplaza abajo
        elif re.match(r'\(pad "(\d+)"', e) and 1 <= int(re.match(r'\(pad "(\d+)"', e).group(1)) <= 88:
            n = int(re.match(r'\(pad "(\d+)"', e).group(1))
            x, y = map(float, re.search(r"\(at ([-\d.]+) ([-\d.]+)\)", e).groups())
            lado_x = abs(x) > abs(y)            # pads de los lados izquierdo/derecho
            s = 1 if (x if lado_x else y) > 0 else -1
            if lado_x:
                nx, ny, sx, sy = s * CENTRO, y, LARGO, ANCHO
            else:
                nx, ny, sx, sy = x, s * CENTRO, ANCHO, LARGO
            e = re.sub(r"\(at [-\d.]+ [-\d.]+\)", f"(at {nx:g} {ny:g})", e, count=1)
            e = re.sub(r"\(size [-\d.]+ [-\d.]+\)", f"(size {sx:g} {sy:g})", e, count=1)
        nuevos.append(e)
    nuevos.append(f'(fp_rect (start {-CRT:g} {-CRT:g}) (end {CRT:g} {CRT:g})\n\t\t(stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd"))')
    nuevos.append('(fp_circle (center -5.35 -5.35) (end -5.25 -5.35)\n\t\t(stroke (width 0.12) (type solid)) (fill yes) (layer "F.SilkS"))')
    s = cab + "\n\t" + "\n\t".join(nuevos) + "\n)\n"
    os.makedirs(os.path.join(OUT, f"{LIB}.pretty"), exist_ok=True)
    with open(os.path.join(OUT, f"{LIB}.pretty", nombre + ".kicad_mod"), "w", encoding="utf-8", newline="\n") as f:
        f.write(s)


D = ("Gowin QN88 (GW2AR-18 QN88/QN88P/QN88PF), QFN-88 10x10mm P0.4mm EP6.74x6.74mm. "
     "Pads IPC-7351B nominal desde UG229-1.6E Fig 4-1 (b 0.15-0.25, L 0.30-0.50); EP, pasta y 3D de la huella ArtInChip de KiCad (mismo cuerpo).")
base = "ArtInChip_QFN-88-1EP_10x10mm_P0.4mm_EP6.74x6.74mm"
huella(base, FP, D)
huella(base + "_ThermalVias", FP_DEF, D + " Vias termicas 4x4, taladro 0.2 mm.")
print(f"símbolo: unidad E/S {len(ci)}/{len(cd)} filas, alto {alto1:.2f} mm; unidad alimentación {len(filas_izq)} filas")
print(f"pads: {ANCHO} x {LARGO} mm, centro {CENTRO} mm (de {CENTRO - LARGO / 2:.4f} a {CENTRO + LARGO / 2:.4f}); courtyard ±{CRT}")
