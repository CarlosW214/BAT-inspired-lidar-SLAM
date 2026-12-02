"""YAML -> models/arreglo_<sensor>/{arreglo_lidar,arreglo_lidar_fijo}/model.sdf

Uso:  ros2 run bat_slam_mapeo generar_modelo --config config/arreglo_tfmini_s.yaml

Se generan dos variantes del mismo arreglo (mismo nombre de instancia
"arreglo_lidar" en el mundo, mismos tópicos):
  * arreglo_lidar       giro a 2π·rev_s' rad/s
  * arreglo_lidar_fijo  giro detenido (velocidad 0), para prueba_pared
El launch apunta GZ_SIM_RESOURCE_PATH a models/arreglo_<sensor>/, así los mundos
pueden incluir model://arreglo_lidar sin depender del sensor elegido.
"""
import argparse
import math
import os
import sys

from bat_slam_mapeo import comun

SDF_VERSION = '1.9'


def _f(x):
    return f'{float(x):.9g}'


def _inercial(masa=0.01, i=1e-6):
    return (f'<inertial><mass>{_f(masa)}</mass><inertia>'
            f'<ixx>{_f(i)}</ixx><ixy>0</ixy><ixz>0</ixz>'
            f'<iyy>{_f(i)}</iyy><iyz>0</iyz><izz>{_f(i)}</izz></inertia></inertial>')


def _sensor_xml(cfg, i):
    s = cfg['sensor']
    nom = f's{i:02d}'
    fh, fv = math.radians(float(s['fov_h_deg'])), math.radians(float(s['fov_v_deg']))
    k = comun.factor_render_h(cfg)
    muestras_h = (int(s['rayos_h']) - 1) * k + 1
    return f"""
        <sensor name="{nom}" type="gpu_lidar">
          <topic>/arreglo/{nom}</topic>
          <update_rate>{_f(cfg['_derivado']['f_s_sim'])}</update_rate>
          <always_on>true</always_on>
          <visualize>false</visualize>
          <gz_frame_id>{nom}</gz_frame_id>
          <lidar>
            <scan>
              <horizontal><samples>{muestras_h}</samples><resolution>1</resolution>
                <min_angle>{_f(-fh / 2)}</min_angle><max_angle>{_f(fh / 2)}</max_angle></horizontal>
              <vertical><samples>{int(s['rayos_v'])}</samples><resolution>1</resolution>
                <min_angle>{_f(-fv / 2)}</min_angle><max_angle>{_f(fv / 2)}</max_angle></vertical>
            </scan>
            <range><min>{_f(s['rango_min_m'])}</min><max>{_f(s['rango_max_m'])}</max><resolution>0.01</resolution></range>
          </lidar>
        </sensor>"""


def _techo_mastil(cfg, xs, zs, th, r_mastil, margen):
    """Altura máxima (mundo) del mástil para que ningún sub-rayo, en ninguna posición
    de cabeceo, lo toque.  Al inclinar la columna, los sensores de abajo quedan
    detrás del eje y sus rayos pasan por encima del mástil."""
    h = float(cfg['arreglo']['altura_centro_m'])
    fv = math.radians(float(cfg['sensor']['fov_v_deg']))
    techo = float('inf')
    for p in cfg['_derivado']['cabeceo_pos_deg']:
        b = math.radians(p)
        for x, z, t in zip(xs, zs, th):
            xo = x * math.cos(b) - z * math.sin(b)              # origen girado alrededor de C
            zo = x * math.sin(b) + z * math.cos(b)
            if xo >= r_mastil:
                continue
            for e in (t + b - fv / 2, t + b + fv / 2):
                # recta z(x) para x en [max(xo, -r), r]; el mínimo está en un extremo
                for xm in (max(xo, -r_mastil), r_mastil):
                    techo = min(techo, h + zo + (xm - xo) * math.tan(e))
    return techo - margen


def generar_sdf(cfg, fijo=False):
    a, cab = cfg['arreglo'], cfg['cabeceo']
    d = cfg['_derivado']
    x0, y0 = (float(v) for v in a['posicion_xy_m'])
    h = float(a['altura_centro_m'])
    xs, zs, th = comun.poses_sensores(cfg)
    con_cabeceo = bool(cab.get('activo', False))
    padre_sensores = 'arco' if con_cabeceo else 'cabezal'
    omega = 0.0 if fijo else d['omega_sim']

    # Visuales solo DETRÁS de los orígenes de los sensores (gpu_lidar ve visuals).
    # Mástil sobre el eje (r < r_mastil) desde el piso hasta debajo del sensor
    # más bajo, y placa del cabezal entre el eje y las caras frontales.
    x_cara_min = float(xs.min())
    margen = 0.005
    r_mastil = min(0.008, 0.5 * x_cara_min)
    z_bajo = h + float(zs.min()) - 0.02
    if con_cabeceo:
        z_bajo = min(z_bajo, _techo_mastil(cfg, xs, zs, th, r_mastil, margen))
    alto_cab = float(zs.max() - zs.min()) + 0.02
    z_cab = float(zs.max() + zs.min()) / 2.0
    x_placa_fin = x_cara_min - margen
    x_placa_ini = -0.02
    largo_placa = x_placa_fin - x_placa_ini
    visual_mastil = ''
    if z_bajo > 0.01:
        visual_mastil = f"""
      <visual name="mastil">
        <pose>0 0 {_f(z_bajo / 2)} 0 0 0</pose>
        <geometry><cylinder><radius>{_f(r_mastil)}</radius><length>{_f(z_bajo)}</length></cylinder></geometry>
        <material><ambient>0.3 0.3 0.3 1</ambient><diffuse>0.3 0.3 0.3 1</diffuse></material>
      </visual>"""
    visual_placa = ''
    if largo_placa > 0.002:
        visual_placa = f"""
      <visual name="placa">
        <pose>{_f(x_placa_ini + largo_placa / 2)} 0 {_f(z_cab)} 0 0 0</pose>
        <geometry><box><size>{_f(largo_placa)} 0.01 {_f(alto_cab)}</size></box></geometry>
        <material><ambient>0.8 0.4 0.1 1</ambient><diffuse>0.8 0.4 0.1 1</diffuse></material>
      </visual>"""

    partes = [f"""<?xml version="1.0"?>
<!-- GENERADO por generar_modelo.py desde {os.path.basename(d['ruta'])}. No editar a mano. -->
<sdf version="{SDF_VERSION}">
  <model name="{comun.NOMBRE_MODELO_FIJO if fijo else comun.NOMBRE_MODELO}">
    <link name="base">
      <pose>{_f(x0)} {_f(y0)} 0 0 0 0</pose>
      {_inercial()}{visual_mastil}
    </link>
    <joint name="fijo_mundo" type="fixed">
      <parent>world</parent>
      <child>base</child>
    </joint>

    <link name="cabezal">
      <pose>{_f(x0)} {_f(y0)} {_f(h)} 0 0 0</pose>
      {_inercial()}{'' if con_cabeceo else visual_placa}
    </link>
    <joint name="giro" type="revolute">
      <parent>base</parent>
      <child>cabezal</child>
      <axis>
        <xyz>0 0 1</xyz>
        <limit><lower>-1e16</lower><upper>1e16</upper><effort>1e6</effort><velocity>1e6</velocity></limit>
        <dynamics><damping>0</damping><friction>0</friction></dynamics>
      </axis>
    </joint>
"""]
    if con_cabeceo:
        partes.append(f"""
    <link name="arco">
      <pose relative_to="cabezal">0 0 0 0 0 0</pose>
      {_inercial()}{visual_placa}
    </link>
    <joint name="cabeceo" type="revolute">
      <parent>cabezal</parent>
      <child>arco</child>
      <axis>
        <xyz>0 1 0</xyz>
        <limit><lower>-1.5</lower><upper>1.5</upper><effort>1e6</effort><velocity>10</velocity></limit>
      </axis>
    </joint>
""")
    for i in range(d['n']):
        nom = f's{i:02d}'
        partes.append(f"""
    <link name="{nom}">
      <!-- elevación {math.degrees(th[i]):.4f} deg  ->  pitch_sdf = -θ -->
      <pose relative_to="{padre_sensores}">{_f(xs[i])} 0 {_f(zs[i])} 0 {_f(-th[i])} 0</pose>
      {_inercial(0.001, 1e-7)}{_sensor_xml(cfg, i)}
    </link>
    <joint name="fijo_{nom}" type="fixed">
      <parent>{padre_sensores}</parent>
      <child>{nom}</child>
    </joint>
""")
    partes.append(f"""
    <plugin filename="gz-sim-joint-controller-system" name="gz::sim::systems::JointController">
      <joint_name>giro</joint_name>
      <initial_velocity>{_f(omega)}</initial_velocity>
    </plugin>
    <plugin filename="gz-sim-joint-state-publisher-system" name="gz::sim::systems::JointStatePublisher">
    </plugin>
""")
    if con_cabeceo:
        # use_velocity_commands + cmd_max: gz-sim mueve la articulación a velocidad
        # constante cmd_max hasta llegar (sin cmd_max el salto es instantáneo).
        w = d['omega_cabeceo_sim']
        limite = '' if w is None else f'\n      <cmd_max>{_f(w)}</cmd_max>\n      <cmd_min>{_f(-w)}</cmd_min>'
        partes.append(f"""
    <!-- posiciones de cabeceo (elevación): {', '.join(f'{p:+.2f}°' for p in d['cabeceo_pos_deg'])}; orden {cab['orden']} -->
    <plugin filename="gz-sim-joint-position-controller-system" name="gz::sim::systems::JointPositionController">
      <joint_name>cabeceo</joint_name>
      <topic>/arreglo/cabeceo</topic>
      <use_velocity_commands>true</use_velocity_commands>
      <p_gain>20</p_gain>{limite}
      <initial_position>{_f(comun.objetivo_cabeceo(cfg, 0))}</initial_position>
    </plugin>
""")
    partes.append('  </model>\n</sdf>\n')
    return ''.join(partes)


def _model_config(nombre, cfg, fijo):
    return f"""<?xml version="1.0"?>
<model>
  <name>{nombre}</name>
  <version>1.0</version>
  <sdf version="{SDF_VERSION}">model.sdf</sdf>
  <description>Arreglo de {cfg['_derivado']['n']} LiDAR {cfg['sensor']['modelo']} ({cfg['arreglo']['geometria']}){' con giro detenido' if fijo else ''}. Generado desde {os.path.basename(cfg['_derivado']['ruta'])}.</description>
</model>
"""


def dir_recursos(cfg, dir_models):
    var = cfg['cabeceo'].get('variante', '')
    return os.path.join(dir_models, 'arreglo_' + cfg['_derivado']['slug'] + (f'_cab_{var}' if var else ''))


def generar(cfg, dir_models):
    """Escribe ambas variantes. Devuelve el directorio que va en GZ_SIM_RESOURCE_PATH."""
    base = dir_recursos(cfg, dir_models)
    for nombre, fijo in ((comun.NOMBRE_MODELO, False), (comun.NOMBRE_MODELO_FIJO, True)):
        d = os.path.join(base, nombre)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, 'model.sdf'), 'w', encoding='utf-8') as f:
            f.write(generar_sdf(cfg, fijo))
        with open(os.path.join(d, 'model.config'), 'w', encoding='utf-8') as f:
            f.write(_model_config(nombre, cfg, fijo))
    return base


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--config', required=True)
    ap.add_argument('--models', default=None, help='directorio models/ (por defecto el del paquete del YAML)')
    ap.add_argument('--cabeceo', default=None, help='variante de cabeceo del YAML (Paso 7), p. ej. guia | amplio')
    args = ap.parse_args(argv if argv is not None else sys.argv[1:])
    ruta = comun.resolver_config(args.config)
    cfg = comun.cargar_config(ruta, avisar=lambda m: print('ADVERTENCIA:', m, file=sys.stderr),
                              cabeceo=args.cabeceo)
    dir_models = args.models or os.path.join(comun.dir_paquete_desde_config(ruta), 'models')
    base = generar(cfg, dir_models)
    d = cfg['_derivado']
    print(f'Modelo generado en {base}/{{{comun.NOMBRE_MODELO},{comun.NOMBRE_MODELO_FIJO}}}')
    print(f"  f_s' = {d['f_s_sim']:.4g} Hz, rev_s' = {d['rev_s_sim']:.4g} rev/s, "
          f"ω' = {d['omega_sim']:.6g} rad/s, Δaz = {d['delta_az_deg']:.4f}°")


if __name__ == '__main__':
    main()
