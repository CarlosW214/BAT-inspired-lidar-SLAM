"""Simulación del arreglo LiDAR en Gazebo Harmonic + puente ROS 2 + ensamblador.

  ros2 launch bat_slam_mapeo simulacion.launch.py config:=tfmini_s mundo:=sala_vacia rviz:=true

Argumentos:
  config      ruta al YAML o nombre corto (tfmini_s | tf_nova)
  mundo       ruta al .sdf o nombre (sala_vacia | prueba_pared | salon_objetos)
  rviz        true | false
  gui         true | false   (false: gz sim servidor con --headless-rendering)
  reduccion   ''  (usa la del YAML) | min | media | media_ponderada
  vueltas     0 (usa evaluacion.vueltas_por_corrida) | N
  salir       true | false   (cierra todo al guardar N vueltas)
  cabeceo     ''  (lo que diga el YAML) | no | guia | amplio | <variante de cabeceo.variantes>
  resultados  carpeta de salida; vacío -> resultados/pruebas/ (así una corrida a mano no pisa las
              corridas entregadas: los scripts correr_*.sh pasan resultados:=<paquete>/resultados)
  semilla, etiqueta  (ver ensamblador_nube)

Antes de lanzar Gazebo se regeneran, desde el YAML, el modelo del arreglo y los
mundos sala_vacia / prueba_pared (el YAML es la única fuente de verdad).
"""
import os
import subprocess
import time

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (AppendEnvironmentVariable, DeclareLaunchArgument, EmitEvent,
                            IncludeLaunchDescription, LogInfo, OpaqueFunction, RegisterEventHandler)
from launch.event_handlers import OnProcessExit, OnShutdown
from launch.events import Shutdown
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

from bat_slam_mapeo import comun, generar_modelo, generar_mundos


def _matar_gz(ruta_mundo):
    """Al cerrar el launch, `gz sim` (envoltorio ruby) puede morir dejando huérfano al
    servidor, que sigue publicando en los mismos tópicos y contamina la corrida
    siguiente.  Se le manda SIGINT y, si a los 3 s sigue vivo, SIGKILL."""
    patrones = [f'gz sim -r {ruta_mundo}', '^gz sim server', '^gz sim gui']

    def vivos():
        return any(subprocess.run(['pgrep', '-f', p], capture_output=True).returncode == 0 for p in patrones)

    def accion(context):
        for p in patrones:
            subprocess.run(['pkill', '-INT', '-f', p], capture_output=True)
        t0 = time.time()
        while vivos() and time.time() - t0 < 3.0:
            time.sleep(0.1)
        for p in patrones:
            subprocess.run(['pkill', '-KILL', '-f', p], capture_output=True)
    return accion


def _bool(context, nombre):
    return LaunchConfiguration(nombre).perform(context).strip().lower() in ('1', 'true', 'si', 'sí', 'yes')


def configurar(context):
    share = get_package_share_directory('bat_slam_mapeo')
    avisos = []
    ruta_cfg = comun.resolver_config(LaunchConfiguration('config').perform(context), share)
    cabeceo = LaunchConfiguration('cabeceo').perform(context).strip()
    cfg = comun.cargar_config(ruta_cfg, avisar=avisos.append, cabeceo=cabeceo)
    dir_pkg = comun.dir_paquete_desde_config(ruta_cfg)
    recursos = generar_modelo.generar(cfg, os.path.join(dir_pkg, 'models'))
    generar_mundos.generar(cfg, os.path.join(dir_pkg, 'worlds'))
    ruta_mundo = comun.resolver_mundo(LaunchConfiguration('mundo').perform(context), dir_pkg)
    nombre = comun.nombre_mundo_sdf(ruta_mundo)
    fijo = comun.mundo_usa_giro_fijo(ruta_mundo)
    gui = _bool(context, 'gui')
    n = cfg['_derivado']['n']

    acciones = [LogInfo(msg=f'ADVERTENCIA: {a}') for a in avisos]
    acciones += [
        LogInfo(msg=f'config={ruta_cfg}  mundo={ruta_mundo} ({nombre})  modelo en {recursos}'),
        LogInfo(msg=(f"cabeceo '{cfg['cabeceo']['variante']}': posiciones "
                     f"{', '.join(f'{p:+.2f}°' for p in cfg['_derivado']['cabeceo_pos_deg'])} "
                     f"({cfg['cabeceo']['orden']})") if cfg['cabeceo']['activo'] else 'cabeceo apagado'),
        RegisterEventHandler(OnShutdown(on_shutdown=[OpaqueFunction(function=_matar_gz(ruta_mundo))])),
        AppendEnvironmentVariable('GZ_SIM_RESOURCE_PATH', recursos),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(
                get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py')),
            launch_arguments={'gz_args': f'-r {ruta_mundo}' + ('' if gui else ' -s --headless-rendering'),
                              'on_exit_shutdown': 'true'}.items()),
    ]
    puentes = ['/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock',
               f'/world/{nombre}/model/{comun.NOMBRE_MODELO}/joint_state@sensor_msgs/msg/JointState[gz.msgs.Model']
    puentes += [f'/arreglo/s{i:02d}/points@sensor_msgs/msg/PointCloud2[gz.msgs.PointCloudPacked' for i in range(n)]
    if cfg['cabeceo'].get('activo', False):
        puentes.append('/arreglo/cabeceo@std_msgs/msg/Float64]gz.msgs.Double')
    acciones.append(Node(package='ros_gz_bridge', executable='parameter_bridge', name='puente_gz',
                         arguments=puentes, parameters=[{'use_sim_time': True}], output='screen'))

    ens = Node(package='bat_slam_mapeo', executable='ensamblador_nube', name='ensamblador_nube', output='screen',
               parameters=[{'use_sim_time': True, 'config': ruta_cfg, 'mundo': nombre, 'giro_fijo': fijo,
                            'reduccion': LaunchConfiguration('reduccion').perform(context),
                            'vueltas': int(LaunchConfiguration('vueltas').perform(context) or 0),
                            'semilla': int(LaunchConfiguration('semilla').perform(context) or 0),
                            'etiqueta': LaunchConfiguration('etiqueta').perform(context),
                            'resultados': (LaunchConfiguration('resultados').perform(context).strip()
                                           or os.path.join(dir_pkg, 'resultados', 'pruebas')),
                            'cabeceo': cabeceo,
                            'salir_al_terminar': _bool(context, 'salir')}])
    acciones.append(ens)
    if _bool(context, 'salir'):
        acciones.append(RegisterEventHandler(OnProcessExit(
            target_action=ens, on_exit=[EmitEvent(event=Shutdown(reason='corrida completa'))])))
    if _bool(context, 'rviz'):
        acciones.append(Node(package='rviz2', executable='rviz2', name='rviz2', output='log',
                             arguments=['-d', os.path.join(share, 'rviz', 'arreglo.rviz')],
                             parameters=[{'use_sim_time': True}]))
    return acciones


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('config', default_value='tfmini_s'),
        DeclareLaunchArgument('mundo', default_value='sala_vacia'),
        DeclareLaunchArgument('rviz', default_value='true'),
        DeclareLaunchArgument('gui', default_value='true'),
        DeclareLaunchArgument('reduccion', default_value=''),
        DeclareLaunchArgument('vueltas', default_value='0'),
        DeclareLaunchArgument('salir', default_value='false'),
        DeclareLaunchArgument('semilla', default_value='0'),
        DeclareLaunchArgument('etiqueta', default_value=''),
        DeclareLaunchArgument('resultados', default_value=''),
        DeclareLaunchArgument('cabeceo', default_value=''),
        OpaqueFunction(function=configurar),
    ])
