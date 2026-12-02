import os
from glob import glob

from setuptools import find_packages, setup

package_name = 'bat_slam_mapeo'


def arbol(origen):
    """Instala un directorio completo (p. ej. models/) conservando la estructura."""
    salida = []
    for raiz, _, archivos in os.walk(origen):
        if archivos:
            salida.append((os.path.join('share', package_name, raiz),
                           [os.path.join(raiz, a) for a in archivos]))
    return salida


setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/config', glob('config/*.yaml')),
        ('share/' + package_name + '/launch', glob('launch/*.py')),
        ('share/' + package_name + '/rviz', glob('rviz/*.rviz')),
        ('share/' + package_name + '/worlds', glob('worlds/*.sdf')),
    ] + arbol('models'),
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='CarlosW214',
    maintainer_email='carlos4562111@gmail.com',
    description='Validación en Gazebo del arreglo LiDAR (objetivo específico 1).',
    license='MIT',
    entry_points={
        'console_scripts': [
            'ensamblador_nube = bat_slam_mapeo.ensamblador_nube:main',
            'evaluar = bat_slam_mapeo.evaluar:main',
            'generar_modelo = bat_slam_mapeo.generar_modelo:main',
            'generar_mundos = bat_slam_mapeo.generar_mundos:main',
        ],
    },
)
