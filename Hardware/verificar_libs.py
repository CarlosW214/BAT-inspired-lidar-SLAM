"""Verifica que las librerías KiCad de Hardware/*/kicad/ se puedan usar bien en un esquemático.

1. Revisión estática de cada símbolo (sin abrir KiCad):
   - extremos de pin en la grilla de 2.54 mm (100 mil), para que los cables encajen;
   - pines apilados con el mismo nombre y uno solo visible; sin pines distintos encimados;
   - números de pin únicos y ningún pin "unspecified";
   - la huella del campo Footprint existe, y sus pads coinciden con los números de pin;
   - el modelo 3D de la huella existe (resuelve ${BATSLAM_HW} y ${KICAD10_3DMODEL_DIR}).
2. Prueba en KiCad: arma el proyecto verificacion_libs/ con su sym-lib-table y fp-lib-table,
   coloca cada símbolo (cada unidad por separado), pone un no-connect en cada extremo de pin
   y corre el ERC con kicad-cli.  Un no-connect que no cae sobre un pin, un pin fuera de grilla
   o una librería que no carga aparecen como violaciones.  También exporta un PDF/PNG.

Uso:  python verificar_libs.py ["C:/Program Files/KiCad/10.0"]
"""
import glob
import json
import os
import re
import subprocess
import sys
import uuid

AQUI = os.path.dirname(os.path.abspath(__file__))
KICAD = sys.argv[1] if len(sys.argv) > 1 else "C:/Program Files/KiCad/10.0"
CLI = os.path.join(KICAD, "bin", "kicad-cli.exe")
SALIDA = os.path.join(AQUI, "verificacion_libs")
GRILLA = 2.54
VARS = {"BATSLAM_HW": AQUI.replace("\\", "/"),
        "KICAD10_3DMODEL_DIR": os.path.join(KICAD, "share/kicad/3dmodels").replace("\\", "/")}


# ---------------------------------------------------------------- s-expresiones
def parse(texto):
    pila = [[]]
    for tok in re.findall(r'\(|\)|"(?:\\.|[^"\\])*"|[^\s()"]+', texto):
        if tok == "(":
            pila.append([])
        elif tok == ")":
            x = pila.pop()
            pila[-1].append(x)
        else:
            pila[-1].append(tok[1:-1].replace('\\"', '"') if tok.startswith('"') else tok)
    return pila[0][0]


def hijos(nodo, clave):
    return [h for h in nodo if isinstance(h, list) and h and h[0] == clave]


def hijo(nodo, clave):
    h = hijos(nodo, clave)
    return h[0] if h else None


def bloque(texto, inicio):
    nivel = 0
    for j in range(inicio, len(texto)):
        if texto[j] == "(":
            nivel += 1
        elif texto[j] == ")":
            nivel -= 1
            if nivel == 0:
                return texto[inicio:j + 1]
    raise ValueError("s-expresión sin cerrar")


# ---------------------------------------------------------------- lectura
def leer_pines(sym):
    """[(unidad, número, nombre, tipo, x, y, rot, largo, oculto)] de un símbolo de librería."""
    nombre = sym[1]
    pines = []
    for sub in hijos(sym, "symbol"):
        m = re.fullmatch(re.escape(nombre) + r"_(\d+)_(\d+)", sub[1])
        unidad = int(m.group(1)) if m else 0
        for p in hijos(sub, "pin"):
            at = hijo(p, "at")
            oculto = "hide" in p or any(h == ["hide", "yes"] for h in p if isinstance(h, list))
            pines.append((unidad, hijo(p, "number")[1], hijo(p, "name")[1], p[1],
                          float(at[1]), float(at[2]), int(float(at[3])) if len(at) > 3 else 0,
                          float(hijo(p, "length")[1]), oculto))
    return pines


def buscar_pretty(lib):
    locales = glob.glob(os.path.join(AQUI, "*", "kicad", f"{lib}.pretty"))
    if locales:
        return locales[0]
    oficial = os.path.join(KICAD, "share/kicad/footprints", f"{lib}.pretty")
    return oficial if os.path.isdir(oficial) else None


def resolver(ruta):
    return re.sub(r"\$\{(\w+)\}", lambda m: VARS.get(m.group(1), m.group(0)), ruta)


# ---------------------------------------------------------------- revisión estática
def revisar(ruta_sym):
    errores, avisos = [], []
    lib = parse(open(ruta_sym, encoding="utf-8").read())
    simbolos = hijos(lib, "symbol")
    for sym in simbolos:
        nombre = sym[1]
        props = {p[1]: p[2] for p in hijos(sym, "property")}
        pines = leer_pines(sym)
        e = lambda msg: errores.append(f"{nombre}: {msg}")

        nums = [p[1] for p in pines]
        for n in sorted(set(x for x in nums if nums.count(x) > 1)):
            e(f"número de pin repetido {n}")
        fuera_100mil = []
        for u, num, nom, tipo, x, y, *_ in pines:
            if tipo == "unspecified":
                e(f"pin {num} ({nom}) sin tipo eléctrico")
            fuera = lambda g: any(abs(round(v / g) * g - v) > 1e-6 for v in (x, y))
            if fuera(GRILLA / 2):
                e(f"pin {num} ({nom}) fuera de la grilla de 1.27 mm: ({x:g}, {y:g})")
            elif fuera(GRILLA):
                fuera_100mil.append(num)
        if fuera_100mil:
            # La grilla por defecto de Eeschema es 1.27 mm (50 mil): conecta, pero KLC pide 2.54 mm
            avisos.append(f"{nombre}: {len(fuera_100mil)} pines en grilla de 1.27 mm, no de 2.54 mm "
                          f"(conectan con la grilla por defecto de 50 mil): {', '.join(fuera_100mil)}")

        # pines en la misma posición dentro de cada unidad (la 0 es común a todas)
        unidades = sorted({p[0] for p in pines} - {0}) or [0]
        for u in unidades:
            pos = {}
            for p in pines:
                if p[0] in (0, u):
                    pos.setdefault((p[4], p[5]), []).append(p)
            for (x, y), grupo in pos.items():
                if len(grupo) < 2:
                    continue
                if len({g[2] for g in grupo}) > 1:
                    e(f"unidad {u}: pines distintos encimados en ({x:g}, {y:g}): "
                      + ", ".join(f"{g[1]}={g[2]}" for g in grupo))
                visibles = [g for g in grupo if not g[8]]
                if len(visibles) != 1:
                    e(f"unidad {u}: pila {grupo[0][2]} en ({x:g}, {y:g}) con {len(visibles)} pines visibles")
                if any(g[3] != "passive" for g in grupo if g[8]):
                    avisos.append(f"{nombre}: pila {grupo[0][2]}: los pines ocultos deberían ser passive")

        if not props.get("Datasheet") or props["Datasheet"] == "~":
            avisos.append(f"{nombre}: sin Datasheet")

        fp = props.get("Footprint", "")
        if ":" not in fp:
            e(f"campo Footprint vacío o sin librería: '{fp}'")
            continue
        lib_fp, nom_fp = fp.split(":", 1)
        pretty = buscar_pretty(lib_fp)
        ruta_fp = os.path.join(pretty, f"{nom_fp}.kicad_mod") if pretty else None
        if not ruta_fp or not os.path.exists(ruta_fp):
            e(f"no encuentro la huella {fp}")
            continue
        huella = parse(open(ruta_fp, encoding="utf-8").read())
        pads = {p[1] for p in hijos(huella, "pad") if p[1] not in ("", '""')}
        faltan, sobran = pads - set(nums), set(nums) - pads
        if faltan:
            e(f"pads de la huella sin pin en el símbolo: {sorted(faltan, key=lambda s: (len(s), s))}")
        if sobran:
            e(f"pines sin pad en la huella: {sorted(sobran, key=lambda s: (len(s), s))}")
        for mod in hijos(huella, "model"):
            r = resolver(mod[1])
            if not os.path.exists(r):
                e(f"modelo 3D no encontrado: {mod[1]}")
        if not hijos(huella, "model"):
            avisos.append(f"{nombre}: la huella no tiene modelo 3D")
    return simbolos, errores, avisos


# ---------------------------------------------------------------- prueba en KiCad
def prop_sch(clave, valor, x, y, oculto):
    h = "\n\t\t\t(hide yes)" if oculto else ""
    return (f'\t\t(property "{clave}" "{valor}"\n\t\t\t(at {x:g} {y:g} 0){h}\n'
            f'\t\t\t(effects\n\t\t\t\t(font\n\t\t\t\t\t(size 1.27 1.27)\n\t\t\t\t)\n\t\t\t)\n\t\t)\n')


def esquematico_prueba(libs):
    """libs: [(alias, ruta_sym, [nodos símbolo])]  ->  texto .kicad_sch"""
    raiz = str(uuid.uuid4())
    lib_symbols, cuerpo = "", ""
    x_cursor, y_base, ref = 30.48, 50.8, 1
    for alias, ruta, simbolos in libs:
        texto = open(ruta, encoding="utf-8").read()
        for sym in simbolos:
            nombre = sym[1]
            i = texto.find(f'(symbol "{nombre}"')
            lib_symbols += "\t\t" + bloque(texto, i).replace(f'(symbol "{nombre}"', f'(symbol "{alias}:{nombre}"', 1) + "\n"
            props = {p[1]: p[2] for p in hijos(sym, "property")}
            pines = leer_pines(sym)
            unidades = sorted({p[0] for p in pines} - {0}) or [1]
            for u in unidades:
                propios = [p for p in pines if p[0] in (0, u)]
                xs, ys = [p[4] for p in propios], [p[5] for p in propios]
                X = x_cursor - min(xs) + 7.62
                X = round(X / GRILLA) * GRILLA
                Y = round((y_base + max(ys)) / GRILLA) * GRILLA
                cuerpo += (f'\t(symbol\n\t\t(lib_id "{alias}:{nombre}")\n\t\t(at {X:g} {Y:g} 0)\n'
                           f'\t\t(unit {u})\n\t\t(exclude_from_sim no)\n\t\t(in_bom yes)\n\t\t(on_board yes)\n'
                           f'\t\t(dnp no)\n\t\t(uuid "{uuid.uuid4()}")\n')
                cuerpo += prop_sch("Reference", f"U{ref}", X, Y - max(ys) - 3.81, False)
                cuerpo += prop_sch("Value", nombre, X, Y - min(ys) + 3.81, False)
                cuerpo += prop_sch("Footprint", props.get("Footprint", ""), X, Y, True)
                cuerpo += prop_sch("Datasheet", props.get("Datasheet", ""), X, Y, True)
                for p in sorted({p[1] for p in pines}):
                    cuerpo += f'\t\t(pin "{p}"\n\t\t\t(uuid "{uuid.uuid4()}")\n\t\t)\n'
                cuerpo += (f'\t\t(instances\n\t\t\t(project "verificacion_libs"\n\t\t\t\t(path "/{raiz}"\n'
                           f'\t\t\t\t\t(reference "U{ref}")\n\t\t\t\t\t(unit {u})\n\t\t\t\t)\n\t\t\t)\n\t\t)\n\t)\n')
                for (px, py) in {(p[4], p[5]) for p in propios}:
                    cuerpo += f'\t(no_connect\n\t\t(at {X + px:g} {Y - py:g})\n\t\t(uuid "{uuid.uuid4()}")\n\t)\n'
                x_cursor = X + max(xs) + 25.4
            ref += 1
    return (f'(kicad_sch\n\t(version 20260306)\n\t(generator "eeschema")\n\t(generator_version "10.0")\n'
            f'\t(uuid "{raiz}")\n\t(paper "A2")\n\t(lib_symbols\n{lib_symbols}\t)\n{cuerpo}'
            f'\t(sheet_instances\n\t\t(path "/"\n\t\t\t(page "1")\n\t\t)\n\t)\n\t(embedded_fonts no)\n)\n')


def main():
    rutas = sorted(r for r in glob.glob(os.path.join(AQUI, "*", "kicad", "*.kicad_sym"))
                   if "original_LCSC" not in r)
    libs, total_err = [], 0
    print("== Revisión estática")
    for ruta in rutas:
        alias = os.path.splitext(os.path.basename(ruta))[0]
        simbolos, errores, avisos = revisar(ruta)
        estado = "OK" if not errores else f"{len(errores)} ERROR(ES)"
        print(f"  {alias:12s} {', '.join(s[1] for s in simbolos):28s} {estado}")
        for x in errores:
            print("     ERROR:", x)
        for x in avisos:
            print("     aviso:", x)
        total_err += len(errores)
        libs.append((alias, ruta, simbolos))

    os.makedirs(SALIDA, exist_ok=True)
    rel = lambda r: "${KIPRJMOD}/" + os.path.relpath(r, SALIDA).replace("\\", "/")
    with open(os.path.join(SALIDA, "sym-lib-table"), "w", encoding="utf-8") as f:
        f.write("(sym_lib_table\n\t(version 7)\n")
        for alias, ruta, _ in libs:
            f.write(f'\t(lib (name "{alias}")(type "KiCad")(uri "{rel(ruta)}")(options "")(descr ""))\n')
        f.write(")\n")
    with open(os.path.join(SALIDA, "fp-lib-table"), "w", encoding="utf-8") as f:
        f.write("(fp_lib_table\n\t(version 7)\n")
        for pretty in sorted(glob.glob(os.path.join(AQUI, "*", "kicad", "*.pretty"))):
            if "original_LCSC" in pretty:
                continue
            alias = os.path.splitext(os.path.basename(pretty))[0]
            f.write(f'\t(lib (name "{alias}")(type "KiCad")(uri "{rel(pretty)}")(options "")(descr ""))\n')
        f.write(")\n")
    pro = os.path.join(SALIDA, "verificacion_libs.kicad_pro")
    if not os.path.exists(pro):
        json.dump({"meta": {"filename": "verificacion_libs.kicad_pro", "version": 1}},
                  open(pro, "w"), indent=2)
    sch = os.path.join(SALIDA, "verificacion_libs.kicad_sch")
    open(sch, "w", encoding="utf-8").write(esquematico_prueba(libs))

    print("\n== ERC en KiCad (cada extremo de pin lleva un no-connect)")
    erc = os.path.join(SALIDA, "erc.json")
    r = subprocess.run([CLI, "sch", "erc", "--format", "json", "--severity-all", "-o", erc, sch],
                       capture_output=True, text=True)
    if r.returncode not in (0, 5) or not os.path.exists(erc):
        print(r.stdout, r.stderr)
        sys.exit("kicad-cli sch erc falló")
    datos = json.load(open(erc, encoding="utf-8"))
    viol = [v for s in datos.get("sheets", []) for v in s.get("violations", [])]
    if not viol:
        print("  sin violaciones")
    tipos = {}
    for v in viol:
        tipos.setdefault((v["severity"], v["type"]), []).append(v)
    for (sev, tipo), vs in sorted(tipos.items()):
        print(f"  {sev:8s} {tipo:32s} x{len(vs)}  ej.: {vs[0]['description']}"
              + (f" | {vs[0]['items'][0]['description']}" if vs[0].get("items") else ""))
    total_err += sum(1 for v in viol if v["severity"] == "error")

    pdf = os.path.join(SALIDA, "verificacion_libs.pdf")
    subprocess.run([CLI, "sch", "export", "pdf", "-o", pdf, sch], capture_output=True)
    print(f"\nProyecto de prueba, ERC y PDF en {SALIDA}")
    print("RESULTADO:", "OK" if total_err == 0 else f"{total_err} error(es)")
    return 1 if total_err else 0


if __name__ == "__main__":
    sys.exit(main())
