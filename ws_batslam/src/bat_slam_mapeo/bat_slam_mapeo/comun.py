"""Utilidades comunes: carga/validación del YAML (única fuente de verdad de la
geometría), cinemática del arreglo y rutas del paquete.

Convenciones (Setup_gazebo.txt, sección 4):
  * Mundo: z hacia arriba, piso en z = 0, eje de giro vertical en posicion_xy_m.
  * Elevación θ positiva = hacia arriba  ->  pitch_sdf = -θ.
  * Columna: sensor i en (r0, 0, h + (i - (N-1)/2)·pitch) en el marco del cabezal.
  * Arco: sensor i en C + R_A·(cos θi, 0, sin θi), con C en el eje a altura h.
  * El origen del sensor es su cara frontal; los rayos empiezan ahí.
"""
import math
import os
import re
import warnings

import numpy as np
import yaml

NOMBRE_MODELO = 'arreglo_lidar'
NOMBRE_MODELO_FIJO = 'arreglo_lidar_fijo'
REDUCCIONES = ('min', 'media', 'media_ponderada')


class ErrorConfig(ValueError):
    pass


def slug(texto):
    return re.sub(r'[^a-z0-9]+', '_', str(texto).lower()).strip('_')


def cargar_config(ruta, avisar=None, cabeceo=None):
    """Lee el YAML y aplica la validación obligatoria (sección 3).

    Devuelve un dict con el contenido del YAML y una clave '_derivado' con
    magnitudes calculadas a partir de él (nunca escritas a mano).

    cabeceo: None/'' -> lo que diga cabeceo.activo en el YAML; 'no' -> apagado;
    otro texto -> activa la variante cabeceo.variantes.<texto> del YAML (Paso 7)."""
    if avisar is None:
        def avisar(msg):
            warnings.warn(msg)
    ruta = os.path.abspath(os.path.expanduser(ruta))
    with open(ruta, 'r', encoding='utf-8') as f:
        cfg = yaml.safe_load(f)

    for sec in ('sensor', 'arreglo', 'giro', 'evaluacion'):
        if sec not in cfg:
            raise ErrorConfig(f'{ruta}: falta la sección "{sec}"')
    s, a, g = cfg['sensor'], cfg['arreglo'], cfg['giro']
    cfg.setdefault('esperado', {})

    ang = [float(x) for x in a['angulos_deg']]
    n = int(a['n_sensores'])
    if len(ang) != n:
        raise ErrorConfig(f'{ruta}: len(angulos_deg)={len(ang)} != n_sensores={n}')
    if any(b <= x for x, b in zip(ang, ang[1:])):
        raise ErrorConfig(f'{ruta}: angulos_deg no está en orden creciente: {ang}')
    if a['geometria'] not in ('columna', 'arco'):
        raise ErrorConfig(f'{ruta}: geometria debe ser "columna" o "arco"')
    if s['reduccion'] not in REDUCCIONES:
        raise ErrorConfig(f'{ruta}: reduccion debe ser una de {REDUCCIONES}')

    f_hz = float(s['frecuencia_hz'])
    rev_s = float(g['rev_s'])
    rev_max = f_hz * float(s['fov_h_deg']) / 360.0
    if rev_s > rev_max:
        avisar(f'{ruta}: rev_s={rev_s} > frecuencia_hz*fov_h_deg/360={rev_max:.4f}; '
               'habrá huecos horizontales entre mediciones.')

    esc = float(g['escala_tiempo'])
    cfg['_derivado'] = {
        'ruta': ruta,
        'slug': slug(s['modelo']),
        'n': n,
        'angulos_rad': np.radians(ang),
        'f_s_sim': f_hz * esc,                     # update_rate en Gazebo
        'rev_s_sim': rev_s * esc,                  # vueltas por segundo simulado
        'omega_sim': 2.0 * math.pi * rev_s * esc,  # rad/s simulado
        'delta_az_deg': 360.0 * rev_s / f_hz,      # paso angular entre mediciones
        'rev_s_max_sin_huecos': rev_max,
    }
    _resolver_cabeceo(cfg, cabeceo, ruta, avisar)
    return cfg


ORDENES_CABECEO = ('zigzag', 'ciclico')
LIMITE_CABECEO_DEG = 85.0          # articulación del SDF: ±1.5 rad
TOL_CABECEO_RAD = 2e-4             # |cabeceo - consigna| menor que esto = servo asentado (0.011°)


def _resolver_cabeceo(cfg, variante, ruta, avisar):
    """Normaliza cfg['cabeceo'] y calcula las K posiciones (elevación, grados).

    Posiciones: inicio + j·paso, j = 0..K-1.  paso_deg: número o 'abanico'
    (= ancho del abanico de haces: θ_max - θ_min + fov_v).  centrado: true ->
    inicio = -(K-1)/2·paso.  Elevación positiva = haces hacia arriba."""
    cab = dict(cfg.get('cabeceo') or {})
    variantes = cab.pop('variantes', None) or {}
    v = '' if variante is None else str(variante).strip()
    if v == '':
        activo, nombre = bool(cab.get('activo', False)), ('yaml' if cab.get('activo', False) else '')
    elif v.lower() in ('no', 'false', 'off', 'ninguno'):
        activo, nombre = False, ''
    elif v == 'yaml':                    # los valores base de la sección (así lo guarda meta.json)
        activo, nombre = True, 'yaml'
    else:
        if v not in variantes:
            raise ErrorConfig(f'{ruta}: cabeceo "{v}" no está en cabeceo.variantes '
                              f'(hay: {", ".join(variantes) or "ninguna"})')
        cab.update(variantes[v])
        activo, nombre = True, v
    cab['activo'], cab['variante'], cab['variantes'] = activo, nombre, variantes
    d = cfg['_derivado']
    if not activo:
        cab['pasos_K'] = 1
        d['cabeceo_pos_deg'] = [0.0]
        d['omega_cabeceo_sim'] = None
        cfg['cabeceo'] = cab
        return
    ang = np.degrees(d['angulos_rad'])
    paso = inicio = None
    if cab.get('posiciones_deg') is not None:            # lista explícita
        pos = [float(p) for p in cab['posiciones_deg']]
        if not pos:
            raise ErrorConfig(f'{ruta}: cabeceo.posiciones_deg está vacía')
    else:
        K = int(cab.get('pasos_K', 1))
        if K < 1:
            raise ErrorConfig(f'{ruta}: cabeceo.pasos_K debe ser >= 1')
        paso = cab.get('paso_deg', 0.0)
        if isinstance(paso, str):
            if paso.strip() != 'abanico':
                raise ErrorConfig(f'{ruta}: cabeceo.paso_deg debe ser un número o "abanico"')
            paso = float(ang.max() - ang.min()) + float(cfg['sensor']['fov_v_deg'])
        paso = float(paso)
        inicio = -(K - 1) / 2.0 * paso if cab.get('centrado', False) else float(cab.get('inicio_deg', 0.0))
        pos = [inicio + j * paso for j in range(K)]
        M = int(cab.get('subpasos', 1))                  # filas intercaladas entre haces
        if M > 1:
            sub = cab.get('subpaso_deg', 'auto')
            if isinstance(sub, str):
                if sub.strip() != 'auto':
                    raise ErrorConfig(f'{ruta}: cabeceo.subpaso_deg debe ser un número o "auto"')
                sub = float(ang.max() - ang.min()) / max(len(ang) - 1, 1) / M
            pos = [p + k * float(sub) for p in pos for k in range(M)]
            cab['subpaso_deg'] = float(sub)
    pos = sorted({round(p, 6) for p in pos})              # el servo las recorre en orden
    K = len(pos)
    if max(abs(p) for p in pos) > LIMITE_CABECEO_DEG:
        raise ErrorConfig(f'{ruta}: posiciones de cabeceo {pos} fuera de ±{LIMITE_CABECEO_DEG}°')
    orden = cab.get('orden', 'zigzag')
    if orden not in ORDENES_CABECEO:
        raise ErrorConfig(f'{ruta}: cabeceo.orden debe ser uno de {ORDENES_CABECEO}')
    vel = cab.get('velocidad_deg_s')
    if vel is None or float(vel) <= 0:
        avisar(f'{ruta}: cabeceo.velocidad_deg_s no definido: el servo se moverá instantáneamente')
        omega = None
    else:
        omega = math.radians(float(vel)) * float(cfg['giro']['escala_tiempo'])
    cab['pasos_K'], cab['paso_deg'], cab['inicio_deg'], cab['orden'] = K, paso, inicio, orden
    d['cabeceo_pos_deg'] = pos
    d['omega_cabeceo_sim'] = omega               # rad/s simulados (None = instantáneo)
    cfg['cabeceo'] = cab


def posicion_cabeceo(cfg, vuelta):
    """Índice de posición (0..K-1) del servo durante la vuelta `vuelta`."""
    K = int(cfg['cabeceo']['pasos_K'])
    if K <= 1:
        return 0
    if cfg['cabeceo'].get('orden', 'zigzag') == 'ciclico':
        return vuelta % K
    p = vuelta % (2 * K)                          # 0,1,..,K-1,K-1,..,1,0,0,1,...
    return p if p < K else 2 * K - 1 - p


def objetivo_cabeceo(cfg, vuelta):
    """Consigna de la articulación SDF `cabeceo` [rad] para la vuelta dada
    (convención SDF: positivo baja el eje x, o sea -elevación)."""
    return -math.radians(cfg['_derivado']['cabeceo_pos_deg'][posicion_cabeceo(cfg, vuelta)])


# ---------------------------------------------------------------- cinemática

def poses_sensores(cfg):
    """Origen (x, z) de cada sensor en el marco del cabezal (y = 0) y su
    elevación θ [rad].  El marco del cabezal está sobre el eje, a altura h
    (para el arco, coincide con el centro C)."""
    a = cfg['arreglo']
    n = cfg['_derivado']['n']
    th = cfg['_derivado']['angulos_rad']
    if a['geometria'] == 'columna':
        x = np.full(n, float(a['r0_m']))
        z = (np.arange(n) - (n - 1) / 2.0) * float(a['pitch_m'])
    else:
        ra = float(a['radio_arco_m'])
        x = ra * np.cos(th)
        z = ra * np.sin(th)
    return x, z, th


def rot_y(b):
    c, s = math.cos(b), math.sin(b)
    return np.array([[c, 0.0, s], [0.0, 1.0, 0.0], [-s, 0.0, c]])


def rot_z_batch(psi):
    """Matrices Rz para un arreglo de ángulos (N,) -> (N,3,3)."""
    c, s = np.cos(psi), np.sin(psi)
    o, u = np.zeros_like(psi), np.ones_like(psi)
    return np.stack([np.stack([c, -s, o], -1),
                     np.stack([s, c, o], -1),
                     np.stack([o, o, u], -1)], -2)


def rot_y_batch(b):
    c, s = np.cos(b), np.sin(b)
    o, u = np.zeros_like(b), np.ones_like(b)
    return np.stack([np.stack([c, o, s], -1),
                     np.stack([o, u, o], -1),
                     np.stack([-s, o, c], -1)], -2)


def centro_cabezal(cfg):
    a = cfg['arreglo']
    x0, y0 = (float(v) for v in a['posicion_xy_m'])
    return np.array([x0, y0, float(a['altura_centro_m'])])


def a_mundo(cfg, sensor, psi, cabeceo, p_sensor):
    """p = T_base · Rz(ψ) · Ry(β) · T_sensor_i · p_sensor

    sensor: (N,) int; psi, cabeceo: (N,) rad (cabeceo en convención de
    articulación SDF: positivo baja el eje x); p_sensor: (N,3) o (N,M,3) en el
    marco del sensor.  Devuelve puntos en el marco del mundo con la misma forma."""
    xs, zs, th = poses_sensores(cfg)
    sensor = np.asarray(sensor, int)
    org = np.stack([xs[sensor], np.zeros(len(sensor)), zs[sensor]], -1)   # (N,3)
    r_s = rot_y_batch(-th[sensor])                                          # (N,3,3)
    r_c = rot_z_batch(np.asarray(psi, float)) @ rot_y_batch(np.asarray(cabeceo, float))
    c = centro_cabezal(cfg)
    p = np.asarray(p_sensor, float)
    if p.ndim == 2:
        q = org + np.einsum('nij,nj->ni', r_s, p)
        return c + np.einsum('nij,nj->ni', r_c, q)
    q = org[:, None, :] + np.einsum('nij,nmj->nmi', r_s, p)
    return c + np.einsum('nij,nmj->nmi', r_c, q)


def origen_mundo(cfg, sensor, psi, cabeceo):
    n = len(np.atleast_1d(sensor))
    return a_mundo(cfg, sensor, psi, cabeceo, np.zeros((n, 3)))


def factor_render_h(cfg):
    """Sobremuestreo horizontal del render de gpu_lidar (opcional, sensor.textura_hd).

    gz-rendering 8 (Ogre2GpuRays::ConfigureCamera) dimensiona la textura del primer
    paso como clamp(nextPow2(max(rayos_h, rayos_v)), 128, 1024) px por cara de
    cubemap (90°).  Con rejillas de 5x5 queda en 128 px: ~0.9° por píxel en el centro
    y errores de elevación de hasta ±0.45° en cada rayo (medido).  Con
    textura_hd: true se renderizan (rayos_h-1)·k+1 columnas, con k tal que haya
    >= 513 columnas (textura de 1024 px, error <= 0.056°); el ensamblador se queda
    con una columna de cada k, que coinciden EXACTAMENTE con la rejilla nominal
    rayos_h x rayos_v.  Por defecto (sin la clave) k = 1, como pide la guía."""
    n_h = int(cfg['sensor']['rayos_h'])
    if not cfg['sensor'].get('textura_hd', False) or n_h < 2:
        return 1
    return int(math.ceil(512.0 / (n_h - 1)))


def direcciones_subrayos(n_h, n_v, fov_h_deg, fov_v_deg):
    """Direcciones nominales (marco del sensor) de la rejilla gpu_lidar.

    Orden: fila = rayo vertical (de min_angle a max_angle), columna = rayo
    horizontal (de min_angle a max_angle).  Devuelve (n_v*n_h, 3) y los ángulos
    (v, h) en radianes de cada sub-rayo."""
    def angulos(n, fov):
        if n <= 1:
            return np.zeros(1)
        return np.radians(np.linspace(-fov / 2.0, fov / 2.0, n))
    v = angulos(n_v, fov_v_deg)
    h = angulos(n_h, fov_h_deg)
    vv, hh = np.meshgrid(v, h, indexing='ij')
    vv, hh = vv.ravel(), hh.ravel()
    d = np.stack([np.cos(vv) * np.cos(hh), np.cos(vv) * np.sin(hh), np.sin(vv)], -1)
    return d, vv, hh


def reducir(dist, ok, modo):
    """Reduce las distancias de los sub-rayos (N,M) a una por medición (N,).
    Las mediciones sin ningún sub-rayo válido devuelven NaN."""
    dist = np.where(ok, dist, np.nan)
    with np.errstate(all='ignore'):
        if modo == 'min':
            r = np.nanmin(np.where(ok, dist, np.inf), axis=1)
            r[~np.isfinite(r)] = np.nan
        elif modo == 'media':
            r = np.nanmean(dist, axis=1)
        elif modo == 'media_ponderada':
            w = np.where(ok, 1.0 / np.square(np.where(ok, dist, 1.0)), 0.0)
            sw = w.sum(axis=1)
            r = np.where(sw > 0, (w * np.where(ok, dist, 0.0)).sum(axis=1) / np.where(sw > 0, sw, 1), np.nan)
        else:
            raise ValueError(modo)
    return r


# ---------------------------------------------------------------- rutas

def dir_paquete_desde_config(ruta_config):
    """Directorio del paquete al que pertenece el YAML (sigue symlinks, así con
    --symlink-install se llega al árbol fuente)."""
    return os.path.dirname(os.path.dirname(os.path.realpath(ruta_config)))


def resolver_config(nombre, share_dir=None):
    """Acepta una ruta, o un nombre corto como 'tfmini_s' / 'arreglo_tfmini_s'."""
    cand = [nombre]
    if share_dir:
        base = os.path.join(share_dir, 'config')
        cand += [os.path.join(base, nombre), os.path.join(base, nombre + '.yaml'),
                 os.path.join(base, 'arreglo_' + nombre + '.yaml')]
    for c in cand:
        c = os.path.expanduser(c)
        if os.path.isfile(c):
            return os.path.abspath(c)
    raise FileNotFoundError(f'No encuentro la configuración "{nombre}" (probé {cand})')


def resolver_mundo(nombre, dir_paquete):
    cand = [nombre, os.path.join(dir_paquete, 'worlds', nombre),
            os.path.join(dir_paquete, 'worlds', nombre + '.sdf')]
    for c in cand:
        c = os.path.expanduser(c)
        if os.path.isfile(c):
            return os.path.abspath(c)
    raise FileNotFoundError(f'No encuentro el mundo "{nombre}" (probé {cand})')


def nombre_mundo_sdf(ruta_mundo):
    with open(ruta_mundo, 'r', encoding='utf-8') as f:
        m = re.search(r'<world\s+name\s*=\s*["\']([^"\']+)["\']', f.read())
    if not m:
        raise ValueError(f'{ruta_mundo}: no encuentro <world name="...">')
    return m.group(1)


def mundo_usa_giro_fijo(ruta_mundo):
    with open(ruta_mundo, 'r', encoding='utf-8') as f:
        return ('model://' + NOMBRE_MODELO_FIJO) in f.read()
