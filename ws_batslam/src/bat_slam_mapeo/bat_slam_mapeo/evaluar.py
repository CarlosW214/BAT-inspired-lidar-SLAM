"""Métricas de la nube de Gazebo y comparación con simulacion_arreglo.py.

Uso:
  ros2 run bat_slam_mapeo evaluar --config <yaml> --mundo <sdf|nombre> --datos resultados/<carpeta>
  ros2 run bat_slam_mapeo evaluar --resumen resultados/          (arma resultados/TABLA_CORRIDAS.md)

Salidas en la carpeta de datos (o --salida): metricas.json, comparacion.md,
vista_superior.png, corte_rz.png, histograma_error.png.

Métricas
  * Error de mapa (todos los mundos): distancia de cada punto a la superficie más
    cercana, con funciones de distancia con signo analíticas (box, cylinder,
    sphere) y poses compuestas modelo -> link -> collision.
  * Detección por objeto: >= 3 puntos a <= 10 cm de su superficie, asignando
    cada punto al objeto más cercano.
  * sala_vacia: cobertura volumétrica (vóxeles atravesados por los sub-rayos),
    piso / techo visibles desde, y verificación de la elevación de cada sensor.
  * prueba_pared: distancia medida por el sensor más cercano a 0° (min, sin ruido).
"""
import argparse
import glob
import json
import math
import os
import sys
import xml.etree.ElementTree as ET

import numpy as np

from bat_slam_mapeo import comun

Z_TOL = 0.03          # guía: piso z < 0.03 m, techo z > techo - 0.03 m
TOL_ARCSENO = 1e-3    # Δz/d hasta 1.001 se acepta como redondeo de un rayo casi vertical
TOL_OCLUSION_M = 0.01  # sub-rayo ocluido: su punto medido está a < 1 cm de OTRO modelo
DET_DIST = 0.10       # guía: detección a <= 10 cm
DET_MIN = 3


# =============================================================== mundo (SDF)

def _rpy(r, p, y):
    cr, sr, cp, sp, cy, sy = math.cos(r), math.sin(r), math.cos(p), math.sin(p), math.cos(y), math.sin(y)
    return np.array([[cy * cp, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr],
                     [sy * cp, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr],
                     [-sp, cp * sr, cp * cr]])


def _pose(el, avisos):
    p = el.find('pose')
    T = np.eye(4)
    if p is None or not (p.text or '').strip():
        return T
    if p.get('relative_to'):
        avisos.append(f'pose con relative_to="{p.get("relative_to")}" en <{el.tag} name="{el.get("name")}">: '
                      'se interpreta relativa al padre')
    v = [float(x) for x in p.text.split()]
    if len(v) != 6:
        raise ValueError(f'pose no soportada ({len(v)} valores) en {el.get("name")}')
    if p.get('degrees') == 'true':
        v[3:] = [math.radians(a) for a in v[3:]]
    T[:3, :3] = _rpy(*v[3:])
    T[:3, 3] = v[:3]
    return T


def cargar_mundo(ruta):
    """Lista de primitivas: dict(modelo, link, tipo, dims, T (4x4 mundo<-local))."""
    avisos, prims = [], []
    raiz = ET.parse(ruta).getroot()
    mundo = raiz.find('world')

    def recorrer(modelo, T_padre, nombre_top):
        T = T_padre @ _pose(modelo, avisos)
        for link in modelo.findall('link'):
            Tl = T @ _pose(link, avisos)
            geoms = link.findall('collision') or link.findall('visual')
            for g in geoms:
                Tg = Tl @ _pose(g, avisos)
                ge = g.find('geometry')
                if ge is None or len(ge) == 0:
                    continue
                forma = ge[0]
                if forma.tag == 'box':
                    dims = [float(x) for x in forma.find('size').text.split()]
                elif forma.tag == 'cylinder':
                    dims = [float(forma.find('radius').text), float(forma.find('length').text)]
                elif forma.tag == 'sphere':
                    dims = [float(forma.find('radius').text)]
                else:
                    avisos.append(f'{nombre_top}/{link.get("name")}/{g.get("name")}: geometría '
                                  f'"{forma.tag}" no soportada (solo box/cylinder/sphere); se ignora')
                    continue
                prims.append(dict(modelo=nombre_top, link=link.get('name'), tipo=forma.tag,
                                  dims=np.array(dims), T=Tg))
        for sub in modelo.findall('model'):
            recorrer(sub, T, nombre_top)

    nombres = set()
    for m in mundo.findall('model'):
        n = m.get('name')
        if n in nombres:
            avisos.append(f'modelo con nombre repetido: {n}')
        nombres.add(n)
        st = m.find('static')
        if st is None or st.text.strip().lower() not in ('true', '1'):
            avisos.append(f'modelo "{n}" no es static')
        recorrer(m, np.eye(4), n)
    return prims, avisos


def sdf_primitiva(pr, P):
    """Distancia con signo de los puntos P (N,3) a la primitiva."""
    R, t = pr['T'][:3, :3], pr['T'][:3, 3]
    q = (P - t) @ R                    # = R^T (P - t)
    d = pr['dims']
    if pr['tipo'] == 'box':
        e = np.abs(q) - d / 2.0
        return np.linalg.norm(np.maximum(e, 0.0), axis=1) + np.minimum(e.max(axis=1), 0.0)
    if pr['tipo'] == 'cylinder':
        dxy = np.hypot(q[:, 0], q[:, 1]) - d[0]
        dz = np.abs(q[:, 2]) - d[1] / 2.0
        return np.minimum(np.maximum(dxy, dz), 0.0) + np.hypot(np.maximum(dxy, 0.0), np.maximum(dz, 0.0))
    return np.linalg.norm(q, axis=1) - d[0]


def sdf_por_modelo(prims, P):
    """-> (nombres, D) con D (n_modelos, N): SDF de la unión de las primitivas de cada modelo."""
    nombres = sorted({p['modelo'] for p in prims})
    D = np.full((len(nombres), len(P)), np.inf)
    idx = {n: k for k, n in enumerate(nombres)}
    for pr in prims:
        k = idx[pr['modelo']]
        D[k] = np.minimum(D[k], sdf_primitiva(pr, P))
    return nombres, D


def sdf_union(prims, P):
    out = np.full(len(P), np.inf)
    for pr in prims:
        out = np.minimum(out, sdf_primitiva(pr, P))
    return out


def trazar(prims, O, U, t_max, eps=1e-4, iters=600):
    """Sphere tracing: distancia esperada al primer impacto (inf si no hay antes de t_max)."""
    t = np.zeros(len(O))
    activo = np.ones(len(O), bool)
    impacto = np.zeros(len(O), bool)
    for _ in range(iters):
        if not activo.any():
            break
        ia = np.flatnonzero(activo)
        d = sdf_union(prims, O[ia] + t[ia, None] * U[ia])
        golpe = d < eps
        impacto[ia[golpe]] = True
        t[ia[~golpe]] += d[~golpe]
        activo[ia[golpe]] = False
        activo[ia[t[ia] > t_max]] = False
    return np.where(impacto, t, np.inf)


def normal_union(prims, P, h=1e-4):
    g = np.zeros_like(P)
    for k in range(3):
        e = np.zeros(3)
        e[k] = h
        g[:, k] = sdf_union(prims, P + e) - sdf_union(prims, P - e)
    return g / np.linalg.norm(g, axis=1, keepdims=True).clip(1e-12)


# =============================================================== datos

def cargar_datos(carpeta, vueltas=None):
    archivos = sorted(glob.glob(os.path.join(carpeta, 'vuelta_*.npz')))
    if vueltas:
        archivos = [a for a in archivos if int(os.path.basename(a)[7:10]) in vueltas]
    if not archivos:
        raise FileNotFoundError(f'No hay vuelta_*.npz en {carpeta}')
    partes = [dict(np.load(a, allow_pickle=False)) for a in archivos]
    claves_n = [k for k in partes[0] if partes[0][k].ndim >= 1]
    D = {k: np.concatenate([p[k] for p in partes]) for k in claves_n}
    D['n_sin_retorno'] = int(sum(int(p['n_sin_retorno']) for p in partes))
    D['reduccion'] = str(partes[0]['reduccion'])
    D['sigma_m'] = float(partes[0]['sigma_m'])
    D['giro_fijo'] = bool(partes[0]['giro_fijo'])
    D['archivos'] = [os.path.basename(a) for a in archivos]
    D['n_vueltas'] = len(archivos)
    return D


def rehacer_reduccion(cfg, D, modo, semilla):
    """Recalcula d y punto con otra reducción a partir de las distancias de los sub-rayos."""
    ok = D['subrayos_ok']
    dist = D['subrayos_d'].astype(float)
    d = comun.reducir(dist, ok, modo)
    rng = np.random.default_rng(semilla)
    d = d + rng.normal(0, float(cfg['sensor']['sigma_m']), len(d))
    p = np.zeros((len(d), 3))
    p[:, 0] = d
    D = dict(D)
    D['d'] = d
    D['punto'] = comun.a_mundo(cfg, D['sensor'], D['psi'], D['cabeceo'], p)
    D['reduccion'] = modo
    return D


# =============================================================== métricas

def error_mapa(prims, P, umbral):
    nombres, Dm = sdf_por_modelo(prims, P)
    k = np.argmin(np.abs(Dm), axis=0)
    e = np.abs(Dm[k, np.arange(len(P))])
    det = {}
    for j, n in enumerate(nombres):
        sel = (k == j) & (e <= DET_DIST)
        det[n] = int(sel.sum())
    return e, {
        'n_puntos': int(len(P)),
        'media_m': float(e.mean()), 'rmse_m': float(np.sqrt(np.mean(e ** 2))),
        'p95_m': float(np.percentile(e, 95)), 'max_m': float(e.max()),
        'pct_dentro_umbral': float(100.0 * np.mean(e <= umbral)), 'umbral_m': umbral,
    }, {n: {'puntos_a_10cm': c, 'detectado': c >= DET_MIN} for n, c in det.items()}


def cobertura(cfg, O, FIN, OK, zona=None, chunk=4000, caja=None):
    ev = cfg['evaluacion']
    v, R, H = float(ev['voxel_m']), float(ev['r_roi_m']), float(ev['altura_techo_m'])
    alc, rmin = float(ev['alcance_m']), float(cfg['sensor']['rango_min_m'])
    x0, y0 = (float(a) for a in cfg['arreglo']['posicion_xy_m'])
    nx, nz = int(math.ceil(2 * R / v)), int(math.ceil(H / v))
    cx = x0 - R + (np.arange(nx) + 0.5) * v
    cy = y0 - R + (np.arange(nx) + 0.5) * v
    cz = (np.arange(nz) + 0.5) * v
    XX, YY, ZZ = np.meshgrid(cx, cy, cz, indexing='ij')
    rr = np.hypot(XX - x0, YY - y0)
    roi = (rr <= R) & (ZZ <= H)
    if caja is not None:                    # solo el interior de la sala (el eje puede no estar centrado)
        roi &= ((XX >= caja[0]) & (XX <= caja[1]) & (YY >= caja[2]) & (YY <= caja[3])
                & (ZZ >= caja[4]) & (ZZ <= caja[5]))
    visto = np.zeros(nx * nx * nz, bool)
    vec = FIN - O
    L = np.linalg.norm(vec, axis=1)
    U = vec / L[:, None].clip(1e-12)
    L = np.minimum(np.where(OK, L, np.inf), alc)
    s = rmin + np.arange(int(math.ceil((alc - rmin) / (v / 2))) + 1) * (v / 2)
    s = s.astype(np.float32)
    for a in range(0, len(O), chunk):
        o, u, l = O[a:a + chunk].astype(np.float32), U[a:a + chunk].astype(np.float32), L[a:a + chunk]
        P = o[:, None, :] + s[None, :, None] * u[:, None, :]
        m = s[None, :] <= l[:, None]
        ix = np.floor((P[..., 0] - (x0 - R)) / v).astype(np.int64)
        iy = np.floor((P[..., 1] - (y0 - R)) / v).astype(np.int64)
        iz = np.floor(P[..., 2] / v).astype(np.int64)
        m &= (ix >= 0) & (ix < nx) & (iy >= 0) & (iy < nx) & (iz >= 0) & (iz < nz)
        visto[((ix * nx + iy) * nz + iz)[m]] = True
    visto = visto.reshape(nx, nx, nz)
    out = {'cobertura_volumetrica': float((visto & roi).sum() / roi.sum()),
           'voxeles_roi': int(roi.sum()), 'voxel_m': v}
    if zona:
        rc, zc = zona
        cerca = roi & (rr <= rc) & (ZZ <= zc)
        out['cobertura_zona_cercana'] = float((visto & cerca).sum() / cerca.sum())
    # mapa r-z (fracción de azimuts vistos) para la figura
    nr = int(math.ceil(R / v))
    ir = np.minimum((rr / v).astype(int), nr - 1)
    num = np.zeros((nr, nz))
    den = np.zeros((nr, nz))
    for k in range(nz):
        np.add.at(num[:, k], ir[..., k][roi[..., k]], visto[..., k][roi[..., k]])
        np.add.at(den[:, k], ir[..., k][roi[..., k]], 1)
    out['_mapa_rz'] = num / den.clip(1)
    return out


# =============================================================== mapeo 3D

NOMBRES_SALA = ('piso', 'techo', 'pared_xn', 'pared_xp', 'pared_yn', 'pared_yp')


def caja_interior(prims):
    """[xmin, xmax, ymin, ymax, zmin, zmax] del espacio libre entre piso, techo y las cuatro
    paredes (cajas alineadas a los ejes, nombres de generar_mundos / salon_objetos).  None si
    el mundo no las tiene."""
    ext = {}
    for pr in prims:
        if pr['modelo'] in NOMBRES_SALA and pr['tipo'] == 'box':
            c, h = pr['T'][:3, 3], pr['dims'] / 2.0
            ext[pr['modelo']] = (c - h, c + h)
    if any(n not in ext for n in NOMBRES_SALA):
        return None
    return [float(ext['pared_xn'][1][0]), float(ext['pared_xp'][0][0]),
            float(ext['pared_yn'][1][1]), float(ext['pared_yp'][0][1]),
            float(ext['piso'][1][2]), float(ext['techo'][0][2])]


def muestrear_superficie(pr, h):
    """Puntos (N,3) en el mundo sobre la superficie de una primitiva y el área que representa
    cada uno, con separación ≈ h."""
    d = pr['dims']
    pts, areas = [], []

    def rejilla(a, b):
        na, nb = max(1, int(math.ceil(a / h))), max(1, int(math.ceil(b / h)))
        u = (np.arange(na) + 0.5) / na * a - a / 2
        v = (np.arange(nb) + 0.5) / nb * b - b / 2
        U, V = np.meshgrid(u, v, indexing='ij')
        return U.ravel(), V.ravel(), a * b / (na * nb)

    if pr['tipo'] == 'box':
        for eje in range(3):
            o1, o2 = [k for k in range(3) if k != eje]
            u, v, a = rejilla(d[o1], d[o2])
            for signo in (-1, 1):
                q = np.zeros((len(u), 3))
                q[:, eje], q[:, o1], q[:, o2] = signo * d[eje] / 2, u, v
                pts.append(q)
                areas.append(np.full(len(u), a))
    elif pr['tipo'] == 'cylinder':
        r, L = d
        na, nz = max(8, int(math.ceil(2 * math.pi * r / h))), max(1, int(math.ceil(L / h)))
        ang = (np.arange(na) + 0.5) / na * 2 * math.pi
        zz = (np.arange(nz) + 0.5) / nz * L - L / 2
        A, Z = np.meshgrid(ang, zz, indexing='ij')
        pts.append(np.stack([r * np.cos(A).ravel(), r * np.sin(A).ravel(), Z.ravel()], -1))
        areas.append(np.full(A.size, 2 * math.pi * r * L / A.size))
        u, v, a = rejilla(2 * r, 2 * r)
        dentro = np.hypot(u, v) <= r
        if not dentro.any():
            u, v, dentro = np.zeros(1), np.zeros(1), np.ones(1, bool)
        u, v = u[dentro], v[dentro]
        a = math.pi * r * r / len(u)
        for signo in (-1, 1):
            pts.append(np.stack([u, v, np.full(len(u), signo * L / 2)], -1))
            areas.append(np.full(len(u), a))
    else:
        r = d[0]
        n = max(12, int(math.ceil(4 * math.pi * r * r / (h * h))))
        k = np.arange(n) + 0.5
        phi = np.arccos(1 - 2 * k / n)
        th = math.pi * (1 + 5 ** 0.5) * k
        pts.append(r * np.stack([np.cos(th) * np.sin(phi), np.sin(th) * np.sin(phi), np.cos(phi)], -1))
        areas.append(np.full(n, 4 * math.pi * r * r / n))
    q = np.concatenate(pts)
    return q @ pr['T'][:3, :3].T + pr['T'][:3, 3], np.concatenate(areas)


def completitud(cfg, prims, P, umbrales=(0.02, 0.05, 0.10)):
    """Fracción del ÁREA de las superficies reales (dentro de la sala y no tapadas por otro
    sólido) que tiene algún punto medido a ≤ umbral.  Es la "completitud" de una
    reconstrucción 3D; la precisión es el error de mapa."""
    from scipy.spatial import cKDTree
    h = float(cfg['evaluacion'].get('paso_superficie_m', 0.025))
    caja = caja_interior(prims)
    S, A, mod = [], [], []
    for pr in prims:
        s, a = muestrear_superficie(pr, h)
        S.append(s)
        A.append(a)
        mod += [pr['modelo']] * len(s)
    S, A, mod = np.concatenate(S), np.concatenate(A), np.array(mod)
    m = sdf_union(prims, S) > -0.002                     # no está dentro de otro sólido
    if caja is not None:
        e = 0.005
        m &= ((S[:, 0] >= caja[0] - e) & (S[:, 0] <= caja[1] + e) & (S[:, 1] >= caja[2] - e)
              & (S[:, 1] <= caja[3] + e) & (S[:, 2] >= caja[4] - e) & (S[:, 2] <= caja[5] + e))
    S, A, mod = S[m], A[m], mod[m]
    dist, _ = cKDTree(P).query(S, k=1, distance_upper_bound=max(umbrales) * 1.001)
    estructura = np.isin(mod, NOMBRES_SALA)
    res = {'paso_superficie_m': h, 'area_m2': float(A.sum()), 'n_muestras': int(len(S)), 'caja_interior': caja}
    for u in umbrales:
        k = f'{u * 100:g}cm'
        res[f'total_{k}'] = float(A[dist <= u].sum() / A.sum())
        res[f'estructura_{k}'] = float(A[estructura & (dist <= u)].sum() / max(A[estructura].sum(), 1e-12))
        res[f'objetos_{k}'] = (float(A[~estructura & (dist <= u)].sum() / A[~estructura].sum())
                               if (~estructura).any() else None)
    u5 = 0.05
    res['por_modelo_5cm'] = {n: float(A[(mod == n) & (dist <= u5)].sum() / A[mod == n].sum())
                             for n in sorted(set(mod))}
    return res


def visibles(cfg, D):
    """Piso / techo visibles desde: a partir de las puntas de los sub-rayos (huella
    real del haz, equivalente a la definición de Python) y de los puntos reducidos."""
    H = float(cfg['evaluacion']['altura_techo_m'])
    eje = np.array([float(a) for a in cfg['arreglo']['posicion_xy_m']])
    ok = D['subrayos_ok']
    fin = D['subrayos_fin'].astype(float)
    org = np.repeat(D['origen'][:, None, :], fin.shape[1], axis=1)
    res = {}
    for nombre, sel_fin, sel_pt in (
            ('piso', ok & (fin[..., 2] < Z_TOL), D['punto'][:, 2] < Z_TOL),
            ('techo', ok & (fin[..., 2] > H - Z_TOL), D['punto'][:, 2] > H - Z_TOL)):
        f = fin[sel_fin]
        o = org[sel_fin]
        p = D['punto'][sel_pt]
        po = D['origen'][sel_pt]
        res[nombre] = {
            'subrayos_desde_sensor_m': float(np.min(np.linalg.norm(f[:, :2] - o[:, :2], axis=1))) if len(f) else None,
            'subrayos_desde_eje_m': float(np.min(np.linalg.norm(f[:, :2] - eje, axis=1))) if len(f) else None,
            'puntos_desde_sensor_m': float(np.min(np.linalg.norm(p[:, :2] - po[:, :2], axis=1))) if len(p) else None,
            'puntos_desde_eje_m': float(np.min(np.linalg.norm(p[:, :2] - eje, axis=1))) if len(p) else None,
            'n_subrayos': int(len(f)), 'n_puntos': int(len(p)),
        }
    return res


def verificar_elevaciones(cfg, prims, D, max_rayos=150000, semilla=0, filas=None):
    """Para los sub-rayos cuyo impacto esperado (trazado sobre el mundo con la
    dirección nominal) cae en una superficie horizontal, despeja la elevación del
    sensor a partir de la distancia MEDIDA:  sin(e) = Δz / d  ->  θ.  Un pitch con
    el signo equivocado produce Δz/d imposibles o θ muy distintos.

    Con cabeceo, la elevación esperada es θ_i + posición ordenada al servo (la
    consigna `cabeceo_cmd`, no el ángulo leído de la articulación): así la prueba
    detecta también un servo que no llega o un signo invertido.  `filas` (bool, N)
    restringe las mediciones usadas (p. ej. una posición, servo asentado)."""
    s = cfg['sensor']
    n = cfg['_derivado']['n']
    _, _, th = comun.poses_sensores(cfg)
    N, M = D['subrayos_ok'].shape
    w, h = int(s['rayos_h']), int(s['rayos_v'])
    dirs, _, _ = comun.direcciones_subrayos(w, h, float(s['fov_h_deg']), float(s['fov_v_deg']))
    if dirs.shape[0] != M:
        return {'error': f'rejilla {M} != rayos_h*rayos_v {w * h}'}
    rng = np.random.default_rng(semilla)
    sel = np.arange(N * M)
    if filas is not None:
        sel = sel[np.repeat(np.asarray(filas, bool), M)]
    if len(sel) > max_rayos:
        sel = np.sort(rng.choice(sel, max_rayos, replace=False))
    im, jm = sel // M, sel % M
    sen, psi, cab = D['sensor'][im], D['psi'][im], D['cabeceo'][im]
    O = D['origen'][im]
    U = comun.a_mundo(cfg, sen, psi, cab, dirs[jm]) - O                 # dirección nominal (unitaria)
    t_esp = trazar(prims, O, U, float(s['rango_max_m']))
    P = O + np.where(np.isfinite(t_esp), t_esp, 0)[:, None] * U
    nrm = normal_union(prims, P)
    horiz = np.isfinite(t_esp) & (np.abs(nrm[:, 2]) > 0.999)
    d_med = D['subrayos_d'][im, jm].astype(float)
    okm = D['subrayos_ok'][im, jm]
    # residuo general (cualquier superficie): distancia medida - esperada
    rr = okm & np.isfinite(t_esp)
    resid = d_med[rr] - t_esp[rr]
    # Ocluido: el punto MEDIDO (a lo largo de la dirección nominal) cae sobre la superficie de
    # OTRO modelo, antes del impacto horizontal esperado.  Pasa en siluetas (borde del poste):
    # el rayo real lo toca y el trazado nominal pasa rozando.  Tiene que ser otro modelo: un
    # rayo rasante al piso queda a < 1 cm del mismo piso mucho antes del impacto y no es una
    # oclusión.  Un signo invertido no produce esto (el punto medido no cae sobre ninguna
    # superficie) y sigue saliendo como imposible.
    ocluido = np.zeros(len(t_esp), bool)
    k = np.where(horiz & okm & (d_med < t_esp - TOL_OCLUSION_M))[0]
    if len(k):
        _, d_esp = sdf_por_modelo(prims, P[k])
        _, d_pm = sdf_por_modelo(prims, O[k] + d_med[k, None] * U[k])
        d_pm = np.abs(d_pm)
        d_pm[np.argmin(np.abs(d_esp), axis=0), np.arange(len(k))] = np.inf   # excluye el modelo esperado
        ocluido[k[d_pm.min(axis=0) < TOL_OCLUSION_M]] = True
    # elevación
    use = horiz & okm & ~ocluido
    dz = P[use, 2] - O[use, 2]
    se = dz / d_med[use]
    ux, uz = dirs[jm[use], 0], dirs[jm[use], 2]
    A = np.hypot(ux, uz)
    arg = se / A
    # margen de redondeo: un rayo casi vertical da Δz/d apenas mayor que 1 sin que nada esté mal
    imposible = np.abs(arg) > 1 + TOL_ARCSENO
    cab_ref = D['cabeceo_cmd'][im] if 'cabeceo_cmd' in D else cab
    sen_u = sen[use]
    # arcsin solo devuelve [-90°, 90°]: un sub-rayo diseñado para pasar de la vertical (el servo
    # inclina la columna y los haces de arriba superan 90°) va en la otra rama, 180° - arcsin.
    asen = np.arcsin(np.clip(arg, -1, 1))
    nominal = th[sen_u] - cab_ref[use] + np.arctan2(uz, ux)          # elevación de diseño del sub-rayo
    asen = np.where(np.abs(nominal) > np.pi / 2, np.sign(nominal) * np.pi - asen, asen)
    th_est = asen - np.arctan2(uz, ux) + cab_ref[use]                # θ_i = θ' + β_consigna
    # elevación ordenada al servo [rad]; si se mezclan posiciones, la tabla compara contra θ_i
    desplaz = -float(cab_ref[use][0]) if use.any() and np.ptp(cab_ref[use]) < 1e-9 else 0.0
    por_sensor = []
    for i in range(n):
        m = (sen_u == i) & ~imposible
        mi = (sen_u == i) & imposible
        fila = {'sensor': i, 'theta_yaml_deg': float(np.degrees(th[i])),
                'theta_esperado_deg': float(np.degrees(th[i] + desplaz)), 'n_subrayos': int(m.sum()),
                'n_imposibles': int(mi.sum()), 'n_ocluidos': int((ocluido & (sen == i)).sum())}
        if m.sum() >= 5:
            e = np.degrees(th_est[m])
            fila.update({'theta_medido_deg': float(np.median(e) + np.degrees(desplaz)),
                         'error_deg': float(np.median(e) - np.degrees(th[i])),
                         'dispersion_deg': float(np.percentile(e, 84) - np.percentile(e, 16)) / 2,
                         'cumple_0p1': bool(abs(np.median(e) - np.degrees(th[i])) <= 0.1 and mi.sum() == 0)})
        else:
            fila.update({'theta_medido_deg': None, 'error_deg': None, 'cumple_0p1': None,
                         'nota': 'sin impactos en superficies horizontales dentro del rango'})
        por_sensor.append(fila)
    return {'por_sensor': por_sensor,
            'residuo_distancia': {'n': int(len(resid)), 'media_m': float(np.mean(resid)) if len(resid) else None,
                                  'mediana_abs_m': float(np.median(np.abs(resid))) if len(resid) else None,
                                  'p95_abs_m': float(np.percentile(np.abs(resid), 95)) if len(resid) else None,
                                  'max_abs_m': float(np.max(np.abs(resid))) if len(resid) else None},
            'sin_retorno_esperado_con_retorno': int((~np.isfinite(t_esp) & okm).sum()),
            'con_retorno_esperado_sin_retorno': int((np.isfinite(t_esp) & ~okm & (t_esp > float(s['rango_min_m']))).sum())}


def asentado(D):
    """Mediciones con el servo de cabeceo quieto en su consigna (todas si no hay cabeceo)."""
    if 'cabeceo_cmd' not in D:
        return np.ones(len(D['cabeceo']), bool)
    return np.abs(D['cabeceo'] - D['cabeceo_cmd']) < comun.TOL_CABECEO_RAD


def evaluar_cabeceo(cfg, prims, D, semilla=0, err=None):
    """Paso 7: criterio del Paso 5 en cada posición del servo (solo mediciones con el
    servo asentado) y cuánto se mide con el servo en movimiento."""
    cab, cmd = D['cabeceo'], D['cabeceo_cmd']
    asent = np.abs(cab - cmd) < comun.TOL_CABECEO_RAD
    mov_total = int((~asent).sum())
    n_total = len(cab)
    if 'sr_cabeceo' in D and 'sr_cabeceo_cmd' in D:
        mov_total += int((np.abs(D['sr_cabeceo'] - D['sr_cabeceo_cmd']) >= comun.TOL_CABECEO_RAD).sum())
        n_total += len(D['sr_cabeceo'])
    c = cfg['cabeceo']
    K = int(c['pasos_K'])
    grupos = []
    for j, pdeg in enumerate(cfg['_derivado']['cabeceo_pos_deg']):
        filas = asent & (np.abs(cmd + math.radians(pdeg)) < 1e-9)
        el = verificar_elevaciones(cfg, prims, D, semilla=semilla, filas=filas,
                                   max_rayos=max(20000, 150000 // max(K, 1)))
        if 'error' in el:
            grupos.append({'posicion': j, 'elevacion_deg': pdeg, 'error': el['error'], 'cumple': None})
            continue
        ok = [f for f in el['por_sensor'] if f['cumple_0p1'] is not None]
        grupos.append({'posicion': j, 'elevacion_deg': pdeg, 'n_mediciones': int(filas.sum()),
                       'sensores': len(el['por_sensor']), 'sensores_verificados': len(ok),
                       'error_max_deg': max((abs(f['error_deg']) for f in ok), default=None),
                       'cumple': (all(f['cumple_0p1'] for f in ok) if ok else None),
                       'imposibles': sum(f['n_imposibles'] for f in el['por_sensor']),
                       'ocluidos': sum(f.get('n_ocluidos', 0) for f in el['por_sensor']),
                       'por_sensor': el['por_sensor'], 'residuo_distancia': el['residuo_distancia']})
    pct = 100.0 * mov_total / max(n_total, 1)
    errores = {}
    if err is not None:
        for nombre, m in (('asentado', asent), ('en_movimiento', ~asent)):
            e = err[m]
            errores[nombre] = None if not len(e) else {
                'n': int(len(e)), 'media_m': float(np.mean(e)), 'p95_m': float(np.percentile(e, 95)),
                'pct_dentro_umbral': float(100 * np.mean(e <= float(cfg['evaluacion']['umbral_error_m'])))}
    return {'variante': c['variante'], 'posiciones_deg': cfg['_derivado']['cabeceo_pos_deg'],
            'orden': c['orden'], 'pasos_K': K, 'velocidad_deg_s': c.get('velocidad_deg_s'),
            'tiempo_imagen_real_s': K / float(cfg['giro']['rev_s']),
            'pct_en_movimiento': pct, 'sector_en_movimiento_deg_por_vuelta': 3.6 * pct,
            'por_posicion': grupos, 'error_mapa_por_estado_servo': errores,
            'cumple': bool(all(g['cumple'] for g in grupos if g['cumple'] is not None)
                           and any(g['cumple'] is not None for g in grupos))}


def prueba_pared(cfg, D, distancia_pared=3.00, tol=0.03):
    """Distancia con reducción `min` y sin ruido, reconstruida a lo largo del eje del
    sensor -> distancia horizontal desde el eje de giro.

    Criterio (decisión del usuario, 2026-11-09): se evalúa el sensor más cercano a 0°
    cuyo haz NO toca el piso antes de la pared (borde inferior θ - fov_v/2).  Si el
    más cercano a 0° sí ve el piso antes (p. ej. TFmini-S s00), se reporta también,
    pero no se usa para el criterio: su lectura `min` es el piso, por diseño."""
    xs, zs, th = comun.poses_sensores(cfg)
    h = float(cfg['arreglo']['altura_centro_m'])
    borde_inf = th - math.radians(float(cfg['sensor']['fov_v_deg'])) / 2
    with np.errstate(divide='ignore'):
        piso_horiz = np.where(borde_inf < 0, (h + zs) / np.tan(-borde_inf), np.inf)   # desde la cara del sensor
    ve_piso_antes = piso_horiz < (distancia_pared - xs)
    ok, dist = D['subrayos_ok'], D['subrayos_d'].astype(float)
    dmin = comun.reducir(dist, ok, 'min')
    p = np.zeros((len(dmin), 3))
    p[:, 0] = dmin
    P = comun.a_mundo(cfg, D['sensor'], D['psi'], D['cabeceo'], p)
    eje = np.array([float(a) for a in cfg['arreglo']['posicion_xy_m']])
    x_rec = P[:, 0] - eje[0]
    filas = []
    for i in range(cfg['_derivado']['n']):
        m = (D['sensor'] == i) & np.isfinite(dmin)
        if not m.any():
            continue
        filas.append({'sensor': i, 'theta_deg': float(np.degrees(th[i])), 'n': int(m.sum()),
                      'd_min_m': float(np.mean(dmin[m])), 'd_min_std_m': float(np.std(dmin[m])),
                      'pared_reconstruida_m': float(np.mean(x_rec[m])),
                      'psi_medio_deg': float(np.degrees(np.mean(D['psi'][m])))})
    for f in filas:
        f['ve_piso_antes_de_la_pared'] = bool(ve_piso_antes[f['sensor']])
        f['piso_desde_m'] = float(piso_horiz[f['sensor']]) if np.isfinite(piso_horiz[f['sensor']]) else None
    i_lit = int(np.argmin(np.abs(th)))
    candidatos = np.flatnonzero(~ve_piso_antes)
    i0 = int(candidatos[np.argmin(np.abs(th[candidatos]))]) if len(candidatos) else i_lit
    f0 = next((f for f in filas if f['sensor'] == i0), None)
    f_lit = next((f for f in filas if f['sensor'] == i_lit), None)
    return {'sensor_mas_cercano_a_0': i_lit, 'sensor_evaluado': i0,
            'nota': (None if i0 == i_lit else
                     f's{i_lit:02d} es el más cercano a 0° pero su haz ve el piso a '
                     f'{piso_horiz[i_lit]:.2f} m, antes de la pared; se evalúa s{i0:02d}.'),
            'resultado_mas_cercano_a_0': f_lit,
            'distancia_pared_m': distancia_pared, 'tolerancia_m': tol,
            'resultado': f0, 'cumple': bool(f0 and abs(f0['pared_reconstruida_m'] - distancia_pared) <= tol),
            'por_sensor': filas}


# =============================================================== figuras

def figuras(cfg, D, err, cob, carpeta, titulo):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    P = D['punto']
    eje = np.array([float(a) for a in cfg['arreglo']['posicion_xy_m']])
    fig, ax = plt.subplots(figsize=(7, 6.4))
    sc = ax.scatter(P[:, 0], P[:, 1], c=P[:, 2], s=0.6, cmap='viridis')
    ax.set_aspect('equal')
    ax.set_xlabel('x [m]')
    ax.set_ylabel('y [m]')
    ax.set_title(f'{titulo}: nube vista desde arriba')
    plt.colorbar(sc, ax=ax, label='z [m]')
    plt.tight_layout()
    plt.savefig(os.path.join(carpeta, 'vista_superior.png'), dpi=140)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 4.6))
    ev = cfg['evaluacion']
    R, H = float(ev['r_roi_m']), float(ev['altura_techo_m'])
    if cob is not None:
        ax.imshow(cob['_mapa_rz'].T, origin='lower', extent=[0, R, 0, H], cmap='Greys_r',
                  vmin=-0.6, vmax=1.0, aspect='auto')
    r = np.linalg.norm(P[:, :2] - eje, axis=1)
    ax.scatter(r, P[:, 2], c=D['sensor'], s=0.5, cmap='tab20')
    alc = float(ev['alcance_m'])
    n = cfg['_derivado']['n']
    sen = np.arange(n)
    estilos = ['-', '--', ':', '-.']
    for j, pdeg in enumerate(cfg['_derivado']['cabeceo_pos_deg']):
        b = np.full(n, -math.radians(pdeg))
        o = comun.origen_mundo(cfg, sen, np.zeros(n), b)
        f = comun.a_mundo(cfg, sen, np.zeros(n), b, np.tile([alc, 0.0, 0.0], (n, 1)))
        for k in range(n):
            ax.plot([o[k, 0] - eje[0], f[k, 0] - eje[0]], [o[k, 2], f[k, 2]], lw=0.4, c='#eb6834',
                    ls=estilos[j % len(estilos)])
    ax.set_xlim(0, R + 0.5)
    ax.set_ylim(-0.1, H + 0.1)
    ax.set_xlabel('distancia horizontal al eje r [m]')
    ax.set_ylabel('z [m]')
    ax.set_title(f'{titulo}: corte lateral r-z' + (' (fondo: fracción de azimuts vistos)' if cob else ''))
    plt.tight_layout()
    plt.savefig(os.path.join(carpeta, 'corte_rz.png'), dpi=140)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 4))
    u = float(ev['umbral_error_m'])
    ax.hist(np.minimum(err, 0.5), bins=100, color='#2a78d6')
    ax.axvline(u, c='k', ls='--', lw=1, label=f'umbral {u * 100:.0f} cm')
    ax.set_xlabel('error punto-superficie [m] (recortado a 0.5)')
    ax.set_ylabel('puntos')
    ax.set_title(f'{titulo}: histograma del error de mapa')
    ax.legend(frameon=False)
    plt.tight_layout()
    plt.savefig(os.path.join(carpeta, 'histograma_error.png'), dpi=140)
    plt.close(fig)


# =============================================================== reporte

def _fmt(x, nd=3):
    return '—' if x is None else (f'{x:.{nd}f}' if isinstance(x, float) else str(x))


def markdown(M):
    L = [f"# {M['modelo']} en `{M['mundo']}`", '',
         f"Datos: `{M['datos']}` ({M['n_vueltas']} vueltas, {M['n_puntos']} puntos, "
         f"{M['n_sin_retorno']} mediciones sin retorno). Reducción: **{M['reduccion']}**, "
         f"σ = {M['sigma_m']} m.", '']
    if M.get('mapeo'):
        mp, c = M['mapeo'], M['mapeo']['completitud']
        L += ['## Mapeo 3D', '',
              f"{mp['posiciones_servo']} posiciones del servo: una imagen 3D tarda {mp['tiempo_imagen_real_s']:.2f} s "
              f"en el dispositivo real ({mp['tiempo_total_real_s']:.1f} s en total), "
              f"{mp['puntos_por_imagen']:.0f} puntos por imagen, {mp['puntos_por_m2']:.0f} puntos/m² de superficie.", '',
              f"Completitud: fracción del área de las superficies reales de la sala ({c['area_m2']:.0f} m², muestreadas "
              f"cada {c['paso_superficie_m'] * 100:g} cm) con algún punto a ≤ d.", '',
              '| d | Total | Piso, techo y paredes | Objetos |', '|---|---|---|---|']
        for d in ('2cm', '5cm', '10cm'):
            ob = c['objetos_' + d]
            ob_txt = '—' if ob is None else '%.1f %%' % (100 * ob)
            L.append(f"| {d} | {100 * c['total_' + d]:.1f} % | {100 * c['estructura_' + d]:.1f} % | {ob_txt} |")
        L += ['', 'Completitud a 5 cm por objeto: ' + ', '.join(f"{k} {100 * v:.0f} %" for k, v in c['por_modelo_5cm'].items()), '']
    if M.get('cabeceo'):
        c = M['cabeceo']
        L += [f"## Cabeceo (Paso 7): variante `{c['variante']}`", '',
              f"Posiciones (elevación): {', '.join(f'{p:+.2f}°' for p in c['posiciones_deg'])}; orden {c['orden']}; "
              f"servo a {_fmt(c['velocidad_deg_s'], 0)} °/s (supuesto). Una imagen 3D = {c['pasos_K']} vueltas = "
              f"{c['tiempo_imagen_real_s']:.2f} s en el dispositivo real.", '',
              f"Mediciones con el servo en movimiento: {c['pct_en_movimiento']:.1f} % "
              f"(≈ {c['sector_en_movimiento_deg_por_vuelta']:.1f}° de azimut por vuelta, en promedio). "
              'Se colocan con el ángulo leído de la articulación, pero se excluyen de la prueba de elevación.', '',
              '| Posición | Elevación ordenada | Mediciones asentadas | Sensores verificados | Error máx. [°] | Imposibles | Ocluidos | ±0.1° |',
              '|---|---|---|---|---|---|---|---|']
        for g in c['por_posicion']:
            if 'error' in g:
                L.append(f"| {g['posicion']} | {g['elevacion_deg']:+.2f}° | — | — | {g['error']} | — | — | — |")
                continue
            L.append(f"| {g['posicion']} | {g['elevacion_deg']:+.2f}° | {g['n_mediciones']} | "
                     f"{g['sensores_verificados']}/{g['sensores']} | {_fmt(g['error_max_deg'], 4)} | "
                     f"{g.get('imposibles', 0)} | {g.get('ocluidos', 0)} | "
                     f"{'—' if g['cumple'] is None else ('sí' if g['cumple'] else '**no**')} |")
        L += ['', f"Criterio del Paso 7 (el del Paso 5 en cada posición): **{'cumple' if c['cumple'] else 'NO cumple'}**. "
              'Ocluidos: sub-rayos cuyo punto medido cae sobre otro objeto antes de la superficie horizontal esperada '
              '(siluetas); no entran en la estimación. Imposibles: Δz/d > 1 sin oclusión (p. ej. un signo invertido).', '']
        es = c.get('error_mapa_por_estado_servo') or {}
        if es:
            L += ['| Servo | Puntos | Error medio | P95 | % ≤ umbral |', '|---|---|---|---|---|']
            for k, v in es.items():
                if v:
                    L.append(f"| {k.replace('_', ' ')} | {v['n']} | {v['media_m']:.4f} m | {v['p95_m']:.4f} m | "
                             f"{v['pct_dentro_umbral']:.1f} % |")
            L.append('')
    if M.get('comparacion'):
        L += ['## Python (`esperado`) vs Gazebo', '',
              '| Métrica | Python | Gazebo | Diferencia abs. | Criterio | ¿Cumple? |',
              '|---|---|---|---|---|---|']
        for c in M['comparacion']:
            L.append(f"| {c['metrica']} | {_fmt(c['python'])} | {_fmt(c['gazebo'])} | {_fmt(c['dif_abs'])} | "
                     f"{c.get('criterio', '—')} | {'—' if c.get('cumple') is None else ('sí' if c['cumple'] else '**no**')} |")
        L.append('')
    if M.get('visibles'):
        L += ['### Piso / techo visibles desde (todas las variantes)', '',
              '| Superficie | sub-rayos, desde la cara del sensor | sub-rayos, desde el eje | puntos reducidos, desde el sensor | puntos reducidos, desde el eje |',
              '|---|---|---|---|---|']
        for k, v in M['visibles'].items():
            L.append(f"| {k} | {_fmt(v['subrayos_desde_sensor_m'])} | {_fmt(v['subrayos_desde_eje_m'])} | "
                     f"{_fmt(v['puntos_desde_sensor_m'])} | {_fmt(v['puntos_desde_eje_m'])} |")
        L.append('')
    e = M['error_mapa']
    L += ['## Error de mapa (distancia punto-superficie)', '',
          f"| Media | RMSE | P95 | Máx. | % ≤ {e['umbral_m'] * 100:.0f} cm |", '|---|---|---|---|---|',
          f"| {e['media_m']:.4f} m | {e['rmse_m']:.4f} m | {e['p95_m']:.4f} m | {e['max_m']:.3f} m | {e['pct_dentro_umbral']:.1f} % |", '']
    obj = {k: v for k, v in M['deteccion'].items() if k.startswith('objetivo')}
    if obj:
        L += ['## Esferas de prueba (10 cm)', '', '| Objeto | Puntos a ≤ 10 cm | ¿Detectado? |', '|---|---|---|']
        for k, v in obj.items():
            L.append(f"| {k} | {v['puntos_a_10cm']} | {'sí' if v['detectado'] else '**no**'} |")
        L.append('')
    if M.get('elevaciones') and 'error' in M['elevaciones']:
        L += ['## Elevación de cada sensor', '', f"No se pudo verificar: {M['elevaciones']['error']}", '']
    elif M.get('elevaciones'):
        el = M['elevaciones']
        L += ['## Elevación de cada sensor (impactos en superficies horizontales)', '',
              '| Sensor | θ YAML [°] | θ medido [°] | Error [°] | sub-rayos | imposibles | ocluidos | ±0.1° |',
              '|---|---|---|---|---|---|---|---|']
        for f in el['por_sensor']:
            L.append(f"| s{f['sensor']:02d} | {f['theta_yaml_deg']:.3f} | {_fmt(f['theta_medido_deg'], 4)} | "
                     f"{_fmt(f['error_deg'], 4)} | {f['n_subrayos']} | {f['n_imposibles']} | {f.get('n_ocluidos', 0)} | "
                     f"{'—' if f['cumple_0p1'] is None else ('sí' if f['cumple_0p1'] else '**no**')} |")
        r = el['residuo_distancia']
        L += ['', f"Residuo de distancia por sub-rayo (medida − esperada por trazado sobre el SDF del mundo): "
                  f"n = {r['n']}, media = {_fmt(r['media_m'], 4)} m, mediana |·| = {_fmt(r['mediana_abs_m'], 4)} m, "
                  f"P95 |·| = {_fmt(r['p95_abs_m'], 4)} m, máx |·| = {_fmt(r['max_abs_m'], 4)} m.", '']
    if M.get('prueba_pared'):
        pp = M['prueba_pared']
        L += ['## Prueba de pared (reducción `min`, sin ruido)', '',
              '| Sensor | θ [°] | d_min [m] | σ d [m] | pared reconstruida desde el eje [m] | ¿ve el piso antes? |',
              '|---|---|---|---|---|---|']
        for f in pp['por_sensor']:
            mark = ' ← evaluado' if f['sensor'] == pp['sensor_evaluado'] else (
                ' (más cercano a 0°)' if f['sensor'] == pp['sensor_mas_cercano_a_0'] else '')
            piso = f"sí, a {f['piso_desde_m']:.2f} m" if f['ve_piso_antes_de_la_pared'] else 'no'
            L.append(f"| s{f['sensor']:02d}{mark} | {f['theta_deg']:.2f} | {f['d_min_m']:.4f} | {f['d_min_std_m']:.4f} | "
                     f"{f['pared_reconstruida_m']:.4f} | {piso} |")
        L += ['', f"Criterio: el sensor más cercano a 0° cuyo haz no ve el piso antes de la pared reporta "
                  f"{pp['distancia_pared_m']:.2f} ± {pp['tolerancia_m']:.2f} m → s{pp['sensor_evaluado']:02d}: "
                  f"{pp['resultado']['pared_reconstruida_m']:.4f} m → **{'cumple' if pp['cumple'] else 'NO cumple'}**."]
        if pp.get('nota'):
            L.append(f"Nota: {pp['nota']}")
        L.append('')
    if M.get('avisos'):
        L += ['## Avisos', ''] + [f'- {a}' for a in M['avisos']] + ['']
    return '\n'.join(L)


def evaluar(args):
    ruta_cfg = comun.resolver_config(args.config)
    avisos = []
    meta = {}
    if os.path.exists(os.path.join(args.datos, 'meta.json')):
        with open(os.path.join(args.datos, 'meta.json'), encoding='utf-8') as f:
            meta = json.load(f)
    cfg = comun.cargar_config(ruta_cfg, avisar=avisos.append, cabeceo=meta.get('cabeceo_variante') or 'no')
    dir_pkg = comun.dir_paquete_desde_config(ruta_cfg)
    ruta_mundo = comun.resolver_mundo(args.mundo, dir_pkg)
    nombre_mundo = comun.nombre_mundo_sdf(ruta_mundo)
    prims, av = cargar_mundo(ruta_mundo)
    avisos += av
    D = cargar_datos(args.datos, args.vueltas)
    if args.reduccion and args.reduccion != D['reduccion']:
        D = rehacer_reduccion(cfg, D, args.reduccion, args.semilla)
        avisos.append(f'reducción recalculada fuera de línea: {args.reduccion}')
    salida = args.salida or args.datos
    os.makedirs(salida, exist_ok=True)
    ev, esp = cfg['evaluacion'], cfg.get('esperado', {}) or {}

    err, stats, det = error_mapa(prims, D['punto'], float(ev['umbral_error_m']))
    M = {'modelo': cfg['sensor']['modelo'], 'mundo': nombre_mundo, 'config': ruta_cfg, 'datos': os.path.abspath(args.datos),
         'n_vueltas': D['n_vueltas'], 'n_puntos': int(len(D['punto'])), 'n_sin_retorno': D['n_sin_retorno'],
         'reduccion': D['reduccion'], 'sigma_m': D['sigma_m'], 'error_mapa': stats, 'deteccion': det,
         'mediciones_por_sensor_por_vuelta': (np.bincount(D['sensor'], minlength=cfg['_derivado']['n'])
                                              / D['n_vueltas']).round(1).tolist(),
         'mediciones_esperadas_por_sensor_por_vuelta': float(cfg['sensor']['frecuencia_hz']) / float(cfg['giro']['rev_s'])}
    comp = []
    cob = None
    hacer_cob = args.cobertura or nombre_mundo == 'sala_vacia'
    if hacer_cob:
        O = np.repeat(D['origen'], D['subrayos_fin'].shape[1], axis=0)
        FIN = D['subrayos_fin'].reshape(-1, 3).astype(float)
        OK = D['subrayos_ok'].ravel()
        if 'sr_origen' in D and len(D['sr_origen']):
            O = np.concatenate([O, np.repeat(D['sr_origen'], D['sr_subrayos_fin'].shape[1], axis=0)])
            FIN = np.concatenate([FIN, D['sr_subrayos_fin'].reshape(-1, 3).astype(float)])
            OK = np.concatenate([OK, D['sr_subrayos_ok'].ravel()])
        zona = None
        if 'r_cerca_m' in ev and 'z_cerca_m' in ev:
            zona = (float(ev['r_cerca_m']), float(ev['z_cerca_m']))
        cob = cobertura(cfg, O, FIN, OK, zona, caja=caja_interior(prims) if nombre_mundo != 'sala_vacia' else None)
        M['cobertura'] = {k: v for k, v in cob.items() if not k.startswith('_')}
        py = esp.get('cobertura_volumetrica')
        g = cob['cobertura_volumetrica']
        comp.append({'metrica': 'cobertura volumétrica [fracción]', 'python': py, 'gazebo': g,
                     'dif_abs': None if py is None else abs(g - py), 'criterio': '≤ 0.03 (3 p.p.)',
                     'cumple': None if py is None else abs(g - py) <= 0.03})
        if zona:
            py = esp.get('cobertura_zona_cercana')
            g = cob['cobertura_zona_cercana']
            comp.append({'metrica': f'cobertura zona cercana (r ≤ {zona[0]:g} m, z ≤ {zona[1]:g} m)', 'python': py,
                         'gazebo': g, 'dif_abs': None if py is None else abs(g - py)})
    if nombre_mundo == 'sala_vacia':
        vis = visibles(cfg, D)
        M['visibles'] = vis
        for k, clave, crit in (('piso', 'piso_visible_desde_m', 0.10), ('techo', 'techo_visible_desde_m', None)):
            py = esp.get(clave)
            g = vis[k]['subrayos_desde_sensor_m']
            dif = None if (py is None or g is None) else abs(g - py)
            comp.append({'metrica': f'{k} visible desde [m] (huella del haz, desde la cara del sensor)', 'python': py,
                         'gazebo': g, 'dif_abs': dif, 'criterio': f'≤ {crit:.2f} m' if crit else '—',
                         'cumple': None if (crit is None or dif is None) else dif <= crit})
        M['elevaciones'] = verificar_elevaciones(cfg, prims, D, semilla=args.semilla, filas=asentado(D))
    if nombre_mundo == 'prueba_pared':
        M['prueba_pared'] = prueba_pared(cfg, D)
        M['elevaciones'] = verificar_elevaciones(cfg, prims, D, semilla=args.semilla)
        M['elevaciones']['nota'] = 'en prueba_pared solo piso/techo son horizontales'
    caja = caja_interior(prims)
    if caja is not None and nombre_mundo != 'sala_vacia':
        K = int(cfg['cabeceo']['pasos_K'])
        t_img = K / float(cfg['giro']['rev_s'])
        M['mapeo'] = {'caja_interior': caja, 'posiciones_servo': int(K),
                      'tiempo_imagen_real_s': t_img, 'tiempo_total_real_s': t_img * D['n_vueltas'],
                      'puntos_por_imagen': len(D['punto']) / D['n_vueltas'],
                      'completitud': completitud(cfg, prims, D['punto'])}
        e = M['mapeo']['completitud']
        dentro = err <= float(ev['umbral_error_m'])
        M['mapeo']['puntos_por_m2'] = float(dentro.sum() / e['area_m2'])
    if cfg['cabeceo']['activo']:
        M['cabeceo'] = evaluar_cabeceo(cfg, prims, D, args.semilla, err)
        for c in comp:      # Python modela el arreglo fijo: sirve de referencia, no de criterio
            c['criterio'], c['cumple'] = 'referencia (Python sin cabeceo)', None
    M['comparacion'] = comp
    M['avisos'] = sorted(set(avisos))
    figuras(cfg, D, err, cob, salida, f"{cfg['sensor']['modelo']} / {nombre_mundo}")
    suf = f"_{D['reduccion']}" if args.reduccion else ''
    with open(os.path.join(salida, f'metricas{suf}.json'), 'w', encoding='utf-8') as f:
        json.dump(M, f, indent=2, ensure_ascii=False)
    md = markdown(M)
    with open(os.path.join(salida, f'comparacion{suf}.md'), 'w', encoding='utf-8') as f:
        f.write(md)
    print(md)


def resumen(carpeta):
    filas = []
    for ruta in sorted(glob.glob(os.path.join(carpeta, '*', 'metricas*.json'))):
        with open(ruta, encoding='utf-8') as f:
            M = json.load(f)
        filas.append((os.path.relpath(ruta, carpeta), M))
    L = ['# Resumen de corridas en Gazebo — Objetivo específico 1', '',
         '| Corrida | Sensor | Mundo | Reducción | Vueltas | Puntos | Cobertura GZ | Cobertura Py | Piso GZ | Piso Py | Techo GZ | Techo Py | Error medio | RMSE | P95 | % ≤ umbral | Pared | Esferas detectadas |',
         '|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    for rel, M in filas:
        comp = {c['metrica'].split(' [')[0].split(' visible')[0]: c for c in M.get('comparacion', [])}
        cv = comp.get('cobertura volumétrica', {})
        pi = comp.get('piso', {})
        te = comp.get('techo', {})
        e = M['error_mapa']
        pp = M.get('prueba_pared')
        obj = {k: v for k, v in M['deteccion'].items() if k.startswith('objetivo')}
        L.append(f"| `{os.path.dirname(rel)}` | {M['modelo']} | {M['mundo']} | {M['reduccion']} | {M['n_vueltas']} | {M['n_puntos']} | "
                 f"{_fmt(cv.get('gazebo'))} | {_fmt(cv.get('python'))} | {_fmt(pi.get('gazebo'))} | {_fmt(pi.get('python'))} | "
                 f"{_fmt(te.get('gazebo'))} | {_fmt(te.get('python'))} | {e['media_m']:.4f} | {e['rmse_m']:.4f} | {e['p95_m']:.4f} | "
                 f"{e['pct_dentro_umbral']:.1f} % | "
                 f"{'—' if not pp else (_fmt(pp['resultado']['pared_reconstruida_m'], 4) + (' ✓' if pp['cumple'] else ' ✗'))} | "
                 f"{'—' if not obj else str(sum(v['detectado'] for v in obj.values())) + '/' + str(len(obj))} |")
    texto = '\n'.join(L) + '\n'
    # La tabla automática va a TABLA_CORRIDAS.md; RESUMEN.md es el informe redactado.
    with open(os.path.join(carpeta, 'TABLA_CORRIDAS.md'), 'w', encoding='utf-8') as f:
        f.write(texto)
    print(texto)


def _leer_metricas(ruta):
    if not os.path.exists(ruta):
        return None
    with open(ruta, encoding='utf-8') as f:
        return json.load(f)


def comparar_cabeceo(carpeta):
    """Paso 7: tabla sin cabeceo (Paso 8) vs variantes de cabeceo, con el MISMO tiempo de
    datos: 3 vueltas sin cabeceo contra una imagen 3D con cabeceo (K = 3 vueltas)."""
    L = ['# Paso 7 — servo de cabeceo: comparación de variantes', '',
         'Mismo tiempo de medición en todas las filas: **3 vueltas** (sin cabeceo: las 3 vueltas del Paso 8; '
         'con cabeceo: la primera imagen 3D, que son K = 3 vueltas, una por posición del servo). '
         'Cobertura, piso y techo: `sala_vacia`. Error de mapa y esferas: `salon_objetos`. '
         'Criterio de elevación y % en movimiento: corrida completa.', '',
         '| Sensor | Servo | Posiciones | Imagen 3D tarda | Cobertura | Zona cercana | Piso desde | Techo desde | '
         'En movimiento | Elevación ±0.1° | Error medio (salón) | % ≤ 10 cm | Esferas (3 vueltas) | Esferas (corrida completa) |',
         '|---|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    hay = False
    for slug_s in ('tfmini_s', 'tf_nova'):
        for var in ('', 'guia', 'amplio'):
            suf = f'_cab_{var}' if var else ''
            sv_full = _leer_metricas(os.path.join(carpeta, f'{slug_s}_sala_vacia{suf}', 'metricas.json'))
            if var:
                sv = _leer_metricas(os.path.join(carpeta, f'{slug_s}_sala_vacia{suf}', 'una_imagen', 'metricas.json'))
                so_dir = os.path.join(carpeta, f'{slug_s}_salon_objetos{suf}')
                so = _leer_metricas(os.path.join(so_dir, 'una_imagen', 'metricas.json'))
                so_full = _leer_metricas(os.path.join(so_dir, 'metricas.json'))
            else:
                sv = sv_full
                so = so_full = None
                for cand in sorted(glob.glob(os.path.join(carpeta, f'{slug_s}_salon_objetos*', 'metricas.json'))):
                    if '_cab_' in cand:
                        continue
                    m = _leer_metricas(cand)
                    ref = _leer_metricas(os.path.join(carpeta, f'{slug_s}_salon_objetos_cab_guia', 'metricas.json'))
                    if ref is None or m['reduccion'] == ref['reduccion']:
                        so = so_full = m
                        break
            if not (sv or so):
                continue
            hay = True
            base = sv or so
            cab = (sv_full or so_full or {}).get('cabeceo')
            modelo = base['modelo']
            if cab:
                pos = ', '.join(f'{p:+.1f}°' for p in cab['posiciones_deg'])
                t_img = f"{cab['tiempo_imagen_real_s']:.2f} s"
                mov = f"{cab['pct_en_movimiento']:.1f} %"
                elev = 'sí' if cab['cumple'] else '**no**'
            else:
                pos, mov = '0°', '—'
                t_img = '—'
                if sv:
                    el = sv.get('elevaciones', {}).get('por_sensor', [])
                    ok = [f['cumple_0p1'] for f in el if f['cumple_0p1'] is not None]
                    elev = ('sí' if all(ok) else '**no**') if ok else '—'
                else:
                    elev = '—'
            if not cab and sv:
                # una vuelta sin cabeceo = una imagen 3D
                rev_s = float(comun.cargar_config(sv['config'], avisar=lambda m: None)['giro']['rev_s'])
                t_img = f'{1 / rev_s:.2f} s'
            cob = (sv or {}).get('cobertura', {})
            vis = (sv or {}).get('visibles', {})
            piso = vis.get('piso', {}).get('subrayos_desde_sensor_m')
            techo = vis.get('techo', {}).get('subrayos_desde_sensor_m')

            def esferas(m):
                if not m:
                    return '—'
                o = {k: v for k, v in m['deteccion'].items() if k.startswith('objetivo')}
                return f"{sum(v['detectado'] for v in o.values())}/{len(o)}" if o else '—'
            e = (so or {}).get('error_mapa')
            err_txt = '—' if not e else '%.1f cm' % (e['media_m'] * 100)
            pct_txt = '—' if not e else '%.1f %%' % e['pct_dentro_umbral']
            L.append(f"| {modelo} | {var or 'sin cabeceo'} | {pos} | {t_img} | "
                     f"{_fmt(cob.get('cobertura_volumetrica'))} | {_fmt(cob.get('cobertura_zona_cercana'))} | "
                     f"{_fmt(piso, 2)} m | {_fmt(techo, 2)} m | {mov} | {elev} | {err_txt} | {pct_txt} | "
                     f"{esferas(so)} | {esferas(so_full)} |")
    if not hay:
        print('No hay corridas con cabeceo en', carpeta)
        return
    texto = '\n'.join(L) + '\n'
    with open(os.path.join(carpeta, 'PASO7_COMPARACION.md'), 'w', encoding='utf-8') as f:
        f.write(texto)
    print(texto)


def comparar_mapeo(carpeta):
    """Tabla de las corridas de mapeo de una carpeta (una fila por corrida): una imagen 3D
    (subcarpeta una_imagen/) y todas las imágenes guardadas."""
    filas = []
    for ruta in sorted(glob.glob(os.path.join(carpeta, '*', 'metricas.json'))):
        with open(ruta, encoding='utf-8') as f:
            todas = json.load(f)
        if 'mapeo' not in todas:
            continue
        r1 = os.path.join(os.path.dirname(ruta), 'una_imagen', 'metricas.json')
        una = None
        if os.path.exists(r1):
            with open(r1, encoding='utf-8') as f:
                una = json.load(f)
        filas.append((os.path.basename(os.path.dirname(ruta)), una, todas))
    if not filas:
        print('No hay corridas con métricas de mapeo en', carpeta)
        return
    filas.sort(key=lambda x: (x[2]['modelo'], x[2]['mapeo']['posiciones_servo'], x[0]))

    def pct(m, k):
        return '—' if not m or m['mapeo']['completitud'].get(k) is None else f"{100 * m['mapeo']['completitud'][k]:.1f} %"

    L = ['# Mapeo 3D — comparación de corridas', '',
         'Completitud: fracción del área de las superficies reales de la sala con algún punto medido a ≤ d '
         '(mide qué tan completa es la reconstrucción). Error: distancia de cada punto a la superficie real '
         '(mide la precisión). "1 imagen" = una pasada completa del servo; "todas" = todas las imágenes guardadas.', '',
         '| Corrida | Sensor | Posiciones del servo | Imagen 3D tarda | Puntos por imagen | Puntos/m² | '
         'Completitud 2 cm | 5 cm | 10 cm | 5 cm objetos | 5 cm (todas) | Imágenes | Error medio | P95 | '
         'Cobertura sala | En movimiento | Esferas |',
         '|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    for nombre, una, todas in filas:
        m1 = una or todas
        mp = todas['mapeo']
        e = m1['error_mapa']
        cob = (m1.get('cobertura') or {}).get('cobertura_volumetrica')
        cab = todas.get('cabeceo')
        obj = {k: v for k, v in m1['deteccion'].items() if k.startswith('objetivo')}
        L.append(f"| `{nombre}` | {todas['modelo']} | {mp['posiciones_servo']} | {mp['tiempo_imagen_real_s']:.2f} s | "
                 f"{m1['mapeo']['puntos_por_imagen']:.0f} | {m1['mapeo']['puntos_por_m2']:.0f} | "
                 f"{pct(m1, 'total_2cm')} | {pct(m1, 'total_5cm')} | {pct(m1, 'total_10cm')} | {pct(m1, 'objetos_5cm')} | "
                 f"{pct(todas, 'total_5cm')} | {todas['n_vueltas']} | {100 * e['media_m']:.1f} cm | {100 * e['p95_m']:.1f} cm | "
                 f"{_fmt(cob)} | {'—' if not cab else '%.1f %%' % cab['pct_en_movimiento']} | "
                 f"{sum(v['detectado'] for v in obj.values())}/{len(obj)} |")
    texto = '\n'.join(L) + '\n'
    with open(os.path.join(carpeta, 'MAPEO_COMPARACION.md'), 'w', encoding='utf-8') as f:
        f.write(texto)
    print(texto)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--config')
    ap.add_argument('--mundo')
    ap.add_argument('--datos')
    ap.add_argument('--salida', default=None)
    ap.add_argument('--vueltas', type=lambda s: [int(x) for x in s.split(',')], default=None,
                    help='índices de vuelta a usar, p. ej. 0,1,2 (por defecto todas)')
    ap.add_argument('--reduccion', choices=comun.REDUCCIONES, default=None,
                    help='recalcula la reducción fuera de línea a partir de los sub-rayos')
    ap.add_argument('--cobertura', action='store_true', help='calcula la cobertura también fuera de sala_vacia')
    ap.add_argument('--semilla', type=int, default=0)
    ap.add_argument('--resumen', default=None, help='carpeta resultados/: arma TABLA_CORRIDAS.md con todas las corridas')
    ap.add_argument('--comparar-cabeceo', default=None, dest='comparar_cabeceo',
                    help='carpeta resultados/: arma PASO7_COMPARACION.md (sin cabeceo vs variantes)')
    ap.add_argument('--comparar-mapeo', default=None, dest='comparar_mapeo',
                    help='carpeta: arma MAPEO_COMPARACION.md con las corridas de mapeo')
    args = ap.parse_args(argv if argv is not None else sys.argv[1:])
    if args.comparar_mapeo:
        comparar_mapeo(args.comparar_mapeo)
        return
    if args.resumen:
        resumen(args.resumen)
        return
    if args.comparar_cabeceo:
        comparar_cabeceo(args.comparar_cabeceo)
        return
    if not (args.config and args.mundo and args.datos):
        ap.error('se requieren --config, --mundo y --datos (o --resumen)')
    evaluar(args)


if __name__ == '__main__':
    main()
