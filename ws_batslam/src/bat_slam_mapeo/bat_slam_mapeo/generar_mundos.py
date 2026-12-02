"""Genera los mundos de prueba:  worlds/sala_vacia.sdf  y  worlds/prueba_pared.sdf
(y la PLANTILLA worlds/salon_objetos.sdf solo si no existe; ese mundo lo diseña
el usuario y nunca se sobrescribe salvo con --plantilla-salon-forzar).

Uso:  ros2 run bat_slam_mapeo generar_mundos --config config/arreglo_tfmini_s.yaml

Del YAML se leen la posición del eje (arreglo.posicion_xy_m) y la altura del
techo (evaluacion.altura_techo_m).  Las dimensiones de la sala y la distancia de
la pared de prueba son geometría del MUNDO (no del arreglo) y están definidas por
la guía Setup_gazebo.txt, sección Paso 3; aquí van como constantes con nombre.

Convenciones que necesita evaluar.py: solo box/cylinder/sphere, todos los
modelos static y con nombre único; las poses pueden anidarse
(modelo -> link -> collision).
"""
import argparse
import math
import os
import sys

from bat_slam_mapeo import comun

# --- Geometría de los mundos de prueba (guía, Paso 3) ---
SALA_LADO_M = 16.0          # piso 16 x 16 m; paredes a ±8 m del eje
ESPESOR_M = 0.10            # espesor de piso, techo y paredes
PARED_PRUEBA_M = 3.00       # prueba_pared: cara de la pared a 3.00 m del eje, dirección +x
PARED_PRUEBA_ANCHO_M = 4.0


def _f(x):
    return f'{float(x):.9g}'


COLORES = {
    'piso': '0.55 0.55 0.5 1', 'techo': '0.85 0.85 0.9 1', 'pared': '0.75 0.72 0.65 1',
    'mesa': '0.55 0.35 0.2 1', 'silla': '0.2 0.3 0.6 1', 'poste': '0.4 0.4 0.4 1',
    'objetivo': '0.9 0.1 0.1 1', 'prueba': '0.2 0.6 0.3 1',
}


def _geom(tipo, dims):
    if tipo == 'box':
        return f'<box><size>{_f(dims[0])} {_f(dims[1])} {_f(dims[2])}</size></box>'
    if tipo == 'cylinder':
        return f'<cylinder><radius>{_f(dims[0])}</radius><length>{_f(dims[1])}</length></cylinder>'
    if tipo == 'sphere':
        return f'<sphere><radius>{_f(dims[0])}</radius></sphere>'
    raise ValueError(tipo)


def modelo_estatico(nombre, pose, partes, color):
    """partes: lista de (tipo, dims, pose_local).  Un link con una collision y
    un visual por parte (misma geometría y pose)."""
    col = COLORES.get(color, color)
    cuerpo = []
    for k, (tipo, dims, pl) in enumerate(partes):
        p = ' '.join(_f(v) for v in pl)
        g = _geom(tipo, dims)
        cuerpo.append(
            f'        <collision name="c{k}"><pose>{p}</pose><geometry>{g}</geometry></collision>\n'
            f'        <visual name="v{k}"><pose>{p}</pose><geometry>{g}</geometry>'
            f'<material><ambient>{col}</ambient><diffuse>{col}</diffuse></material></visual>\n')
    p = ' '.join(_f(v) for v in pose)
    return (f'    <model name="{nombre}">\n      <static>true</static>\n      <pose>{p}</pose>\n'
            f'      <link name="link">\n{"".join(cuerpo)}      </link>\n    </model>\n')


def caja(nombre, centro, tam, color):
    return modelo_estatico(nombre, (*centro, 0, 0, 0), [('box', tam, (0, 0, 0, 0, 0, 0))], color)


def cabecera(nombre_mundo, origen):
    return f"""<?xml version="1.0"?>
<!-- {origen} -->
<sdf version="1.9">
  <world name="{nombre_mundo}">
    <physics name="paso_1ms" type="ignored">
      <max_step_size>0.001</max_step_size>
      <real_time_factor>1.0</real_time_factor>
    </physics>
    <plugin filename="gz-sim-physics-system" name="gz::sim::systems::Physics"/>
    <plugin filename="gz-sim-user-commands-system" name="gz::sim::systems::UserCommands"/>
    <plugin filename="gz-sim-scene-broadcaster-system" name="gz::sim::systems::SceneBroadcaster"/>
    <plugin filename="gz-sim-sensors-system" name="gz::sim::systems::Sensors">
      <render_engine>ogre2</render_engine>
    </plugin>
    <scene>
      <ambient>0.7 0.7 0.7 1</ambient>
      <background>0.85 0.85 0.85 1</background>
      <grid>false</grid>
    </scene>
    <light type="directional" name="sol">
      <cast_shadows>false</cast_shadows>
      <pose>0 0 10 0 0 0</pose>
      <diffuse>0.9 0.9 0.9 1</diffuse>
      <specular>0.1 0.1 0.1 1</specular>
      <direction>-0.4 0.2 -0.9</direction>
    </light>
"""


def pie(fijo=False):
    uri = comun.NOMBRE_MODELO_FIJO if fijo else comun.NOMBRE_MODELO
    return (f'    <include>\n      <uri>model://{uri}</uri>\n      <name>{comun.NOMBRE_MODELO}</name>\n'
            f'    </include>\n  </world>\n</sdf>\n')


def recinto(x0, y0, lx, ly, techo, prefijo=''):
    """Piso (cara superior en z=0), techo (cara inferior en z=techo) y 4 paredes
    con sus caras interiores en x0±lx/2, y0±ly/2."""
    e = ESPESOR_M
    out = [caja(prefijo + 'piso', (x0, y0, -e / 2), (lx + 2 * e, ly + 2 * e, e), 'piso'),
           caja(prefijo + 'techo', (x0, y0, techo + e / 2), (lx + 2 * e, ly + 2 * e, e), 'techo')]
    for nom, cx, cy, sx, sy in (
            ('pared_xp', x0 + lx / 2 + e / 2, y0, e, ly + 2 * e),
            ('pared_xn', x0 - lx / 2 - e / 2, y0, e, ly + 2 * e),
            ('pared_yp', x0, y0 + ly / 2 + e / 2, lx + 2 * e, e),
            ('pared_yn', x0, y0 - ly / 2 - e / 2, lx + 2 * e, e)):
        out.append(caja(prefijo + nom, (cx, cy, techo / 2), (sx, sy, techo), 'pared'))
    return ''.join(out)


def mundo_sala_vacia(cfg):
    x0, y0 = (float(v) for v in cfg['arreglo']['posicion_xy_m'])
    techo = float(cfg['evaluacion']['altura_techo_m'])
    origen = (f'GENERADO por generar_mundos.py desde {os.path.basename(cfg["_derivado"]["ruta"])}. '
              f'Sala {SALA_LADO_M:g} x {SALA_LADO_M:g} x {techo:g} m centrada en el eje.')
    return cabecera('sala_vacia', origen) + recinto(x0, y0, SALA_LADO_M, SALA_LADO_M, techo) + pie()


def mundo_prueba_pared(cfg):
    x0, y0 = (float(v) for v in cfg['arreglo']['posicion_xy_m'])
    techo = float(cfg['evaluacion']['altura_techo_m'])
    origen = (f'GENERADO por generar_mundos.py desde {os.path.basename(cfg["_derivado"]["ruta"])}. '
              f'Sala vacía + pared con su cara a {PARED_PRUEBA_M:.2f} m del eje en +x; giro detenido.')
    pared = caja('pared_prueba', (x0 + PARED_PRUEBA_M + ESPESOR_M / 2, y0, techo / 2),
                 (ESPESOR_M, PARED_PRUEBA_ANCHO_M, techo), 'prueba')
    return (cabecera('prueba_pared', origen) + recinto(x0, y0, SALA_LADO_M, SALA_LADO_M, techo)
            + pared + pie(fijo=True))


def plantilla_salon_objetos(cfg):
    """PLANTILLA de ejemplo.  OJO: la guía pide un aula de 8 x 7 x 3 m "con el
    arreglo en el centro" y esferas a 6 m del eje; ambas cosas no caben juntas
    (la esquina de un aula 8 x 7 centrada está a 5.32 m).  Aquí se conserva el
    tamaño 8 x 7 m y las esferas a 6 m, desplazando el aula: el eje queda a
    1.5 m de la pared -x.  Edítalo a tu gusto."""
    x0, y0 = (float(v) for v in cfg['arreglo']['posicion_xy_m'])
    techo = float(cfg['evaluacion']['altura_techo_m'])
    lx, ly = 8.0, 7.0
    cx, cy = x0 + lx / 2 - 1.5, y0          # centro del aula
    m = []

    def mesa(nombre, x, y, yaw=0.0, largo=1.2, ancho=0.6, alto=0.75):
        partes = [('box', (largo, ancho, 0.03), (0, 0, alto - 0.015, 0, 0, 0))]
        for sx in (-1, 1):
            for sy in (-1, 1):
                partes.append(('box', (0.04, 0.04, alto - 0.03),
                               (sx * (largo / 2 - 0.05), sy * (ancho / 2 - 0.05), (alto - 0.03) / 2, 0, 0, 0)))
        return modelo_estatico(nombre, (x, y, 0, 0, 0, yaw), partes, 'mesa')

    def silla(nombre, x, y, yaw=0.0):
        r, alto, lado = 0.015, 0.45, 0.40          # patas: cilindros de 3 cm de diámetro
        partes = [('box', (lado, lado, 0.02), (0, 0, alto + 0.01, 0, 0, 0)),
                  ('box', (0.02, lado, 0.40), (-lado / 2 + 0.01, 0, alto + 0.22, 0, 0, 0))]
        for sx in (-1, 1):
            for sy in (-1, 1):
                partes.append(('cylinder', (r, alto),
                               (sx * (lado / 2 - 0.03), sy * (lado / 2 - 0.03), alto / 2, 0, 0, 0)))
        return modelo_estatico(nombre, (x, y, 0, 0, 0, yaw), partes, 'silla')

    m.append(recinto(cx, cy, lx, ly, techo))
    m.append(mesa('mesa_1', x0 + 2.0, y0 + 2.4))
    m.append(mesa('mesa_2', x0 + 2.0, y0 - 2.4))
    m.append(mesa('mesa_3', x0 - 0.6, y0 + 2.6, yaw=math.pi / 2))
    m.append(silla('silla_1', x0 + 2.0, y0 + 1.75, yaw=math.pi / 2))
    m.append(silla('silla_2', x0 + 2.0, y0 - 1.75, yaw=-math.pi / 2))
    m.append(silla('silla_3', x0 + 3.6, y0 + 0.0, yaw=math.pi))
    m.append(modelo_estatico('poste', (x0 - 0.9, y0 - 1.0, 0, 0, 0, 0),
                             [('cylinder', (0.05, techo), (0, 0, techo / 2, 0, 0, 0))], 'poste'))
    # Objetivos de prueba: esferas de 10 cm de diámetro a 6 m del eje, a
    # 0.1 / 0.5 / 1.0 / 1.5 m de altura, en azimuts distintos para que no se tapen.
    for h, az in ((0.1, -30.0), (0.5, -10.0), (1.0, 10.0), (1.5, 30.0)):
        a = math.radians(az)
        m.append(modelo_estatico(f'objetivo_h{int(round(h * 100)):03d}',
                                 (x0 + 6.0 * math.cos(a), y0 + 6.0 * math.sin(a), h, 0, 0, 0),
                                 [('sphere', (0.05,), (0, 0, 0, 0, 0, 0))], 'objetivo'))
    origen = ('PLANTILLA generada por generar_mundos.py; este mundo lo diseña el usuario. '
              'Reglas: solo box/cylinder/sphere, modelos static con nombre único, '
              'esferas de prueba con nombre objetivo_*.  Aula 8 x 7 x 3 m; el eje está a 1.5 m '
              'de la pared -x para que quepan las esferas a 6 m.')
    return cabecera('salon_objetos', origen) + ''.join(m) + pie()


def generar(cfg, dir_worlds, plantilla_salon_forzar=False):
    os.makedirs(dir_worlds, exist_ok=True)
    escritos = []
    for nombre, fn in (('sala_vacia', mundo_sala_vacia), ('prueba_pared', mundo_prueba_pared)):
        ruta = os.path.join(dir_worlds, nombre + '.sdf')
        with open(ruta, 'w', encoding='utf-8') as f:
            f.write(fn(cfg))
        escritos.append(ruta)
    ruta = os.path.join(dir_worlds, 'salon_objetos.sdf')
    if plantilla_salon_forzar or not os.path.exists(ruta):
        with open(ruta, 'w', encoding='utf-8') as f:
            f.write(plantilla_salon_objetos(cfg))
        escritos.append(ruta)
    return escritos


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--config', required=True)
    ap.add_argument('--worlds', default=None, help='directorio worlds/ (por defecto el del paquete)')
    ap.add_argument('--plantilla-salon-forzar', action='store_true',
                    help='sobrescribe worlds/salon_objetos.sdf con la plantilla')
    args = ap.parse_args(argv if argv is not None else sys.argv[1:])
    ruta = comun.resolver_config(args.config)
    cfg = comun.cargar_config(ruta, avisar=lambda m: print('ADVERTENCIA:', m, file=sys.stderr))
    dw = args.worlds or os.path.join(comun.dir_paquete_desde_config(ruta), 'worlds')
    for r in generar(cfg, dw, args.plantilla_salon_forzar):
        print('escrito', r)


if __name__ == '__main__':
    main()
