"""Lee load_switch_LiDAR.raw (LTspice, .step de RG y VTO_Q1) y genera las gráficas en graficas/.

Uso:  python graficar.py            (desde esta carpeta, después de correr la simulación)
"""
import os
import re
import sys

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

AQUI = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(AQUI, "load_switch_LiDAR.raw")
LOG = os.path.join(AQUI, "load_switch_LiDAR.log")
SALIDA = os.path.join(AQUI, "graficas")

T_EN_ON, T_EN_OFF = 10e-3, 310e-3   # flancos de LiDAR_EN en la simulación


def leer_raw(ruta):
    """Lector mínimo de .raw binario de LTspice (transitorio, sin compresión)."""
    datos = open(ruta, "rb").read()
    marca = "Binary:\n".encode("utf-16-le")
    i = datos.find(marca)
    cab = datos[:i].decode("utf-16-le")
    nvar = int(re.search(r"No\. Variables:\s*(\d+)", cab).group(1))
    npts = int(re.search(r"No\. Points:\s*(\d+)", cab).group(1))
    lista = re.split(r"^Variables:", cab, flags=re.M)[1]
    nombres = re.findall(r"^\s*\d+\s+(\S+)\s+\S+\s*$", lista, re.M)
    assert len(nombres) == nvar, (len(nombres), nvar)
    flags = re.search(r"Flags:(.*)", cab).group(1)
    tipo = [("t", "<f8")] + [(f"v{k}", "<f8" if "double" in flags else "<f4") for k in range(1, nvar)]
    arr = np.frombuffer(datos[i + len(marca):], dtype=np.dtype(tipo), count=npts)
    t = np.abs(arr["t"])
    cols = {nombres[0]: t}
    for k in range(1, nvar):
        cols[nombres[k]] = arr[f"v{k}"].astype(float)
    # separar los .step: el tiempo vuelve a 0 al empezar cada corrida
    cortes = np.r_[0, np.where(np.diff(t) < 0)[0] + 1, len(t)]
    return [{n: v[a:b] for n, v in cols.items()} for a, b in zip(cortes[:-1], cortes[1:])]


def leer_pasos(ruta_log):
    """Etiquetas de cada .step a partir del .log."""
    txt = open(ruta_log, "rb").read().decode("utf-8", "ignore").replace("\0", "")
    return [(float(rg), float(vto)) for rg, vto in re.findall(r"\.step rg=([\d.eE+-]+) vto_q1=([\d.eE+-]+)", txt)]


def etiqueta(rg, vto):
    vth = "típico (-0.9 V)" if vto > -1.2 else "máximo (-1.3 V)"
    return f"R13 = {rg/1e3:g} kΩ, VGS(th) {vth}"


def estilo(rg, vto):
    color = "tab:red" if rg > 5e3 else "tab:blue"
    linea = "-" if vto > -1.2 else "--"
    return dict(color=color, ls=linea, lw=1.6)


def main():
    pasos = leer_raw(RAW)
    etiquetas = leer_pasos(LOG)
    assert len(pasos) == len(etiquetas) == 4, (len(pasos), len(etiquetas))
    os.makedirs(SALIDA, exist_ok=True)

    def graficar(nombre, titulo, t0, t1, paneles, xlabel_ms=True):
        fig, ejes = plt.subplots(len(paneles), 1, figsize=(10, 2.6 * len(paneles)), sharex=True)
        for eje, (ylabel, fn) in zip(ejes, paneles):
            for p, (rg, vto) in zip(pasos, etiquetas):
                m = (p["time"] >= t0) & (p["time"] <= t1)
                eje.plot(p["time"][m] * 1e3, fn(p)[m], label=etiqueta(rg, vto), **estilo(rg, vto))
            eje.set_ylabel(ylabel)
            eje.grid(True, alpha=0.3)
        for tx in (T_EN_ON, T_EN_OFF):
            if t0 <= tx <= t1:
                for eje in ejes:
                    eje.axvline(tx * 1e3, color="gray", lw=0.8, ls=":")
        ejes[0].legend(fontsize=8, loc="best")
        ejes[0].set_title(titulo)
        ejes[-1].set_xlabel("tiempo [ms]")
        fig.tight_layout()
        fig.savefig(os.path.join(SALIDA, nombre), dpi=130)
        plt.close(fig)

    vout = lambda p: p["V(out)"]
    vgs = lambda p: p["V(g1)"] - p["V(in)"]
    idq1 = lambda p: np.abs(p["Id(MQ1)"])
    vds_mv = lambda p: (p["V(in)"] - p["V(out)"]) * 1e3
    pq1 = lambda p: (p["V(in)"] - p["V(out)"]) * np.abs(p["Id(MQ1)"])

    graficar("1_encendido.png", "Encendido (LiDAR_EN sube en t = 10 ms)", 0, 70e-3,
             [("V(5V_LiDAR) [V]", vout), ("VGS Q1 [V]", vgs), ("|ID| Q1 [A]", idq1), ("P Q1 [W]", pq1)])
    graficar("2_encendido_detalle_1k.png", "Encendido, detalle con R13 = 1 kΩ", 10e-3, 14e-3,
             [("V(5V_LiDAR) [V]", vout), ("|ID| Q1 [A]", idq1), ("P Q1 [W]", pq1)])
    graficar("3_pulsos_de_carga.png", "Encendido completo con pulsos de 0.8 A (1 ms cada 10 ms)", 145e-3, 185e-3,
             [("V(5V_LiDAR) [V]", vout), ("VDS Q1 [mV]", vds_mv), ("|ID| Q1 [A]", idq1)])
    graficar("4_apagado.png", "Apagado (LiDAR_EN baja en t = 310 ms)", 300e-3, 420e-3,
             [("V(5V_LiDAR) [V]", vout), ("VGS Q1 [V]", vgs), ("|ID| Q1 [A]", idq1)])
    graficar("5_vista_general.png", "Ciclo completo (0-600 ms)", 0, 0.6,
             [("V(5V_LiDAR) [V]", vout), ("VGS Q1 [V]", vgs)])
    print("Gráficas en", SALIDA)
    for f in sorted(os.listdir(SALIDA)):
        print("  ", f)


if __name__ == "__main__":
    sys.exit(main())
