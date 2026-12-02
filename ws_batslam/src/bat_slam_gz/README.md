# bat_slam_gz — validación en Gazebo del arreglo LiDAR (objetivo específico 1)

Ubuntu 24.04 · ROS 2 Jazzy · Gazebo Harmonic (gz-sim 8).

## Compilar

```bash
source /opt/ros/jazzy/setup.bash
cd ~/Bat_SLAM/ws_batslam
colcon build --symlink-install
source install/setup.bash
```

## Fuente de verdad

`config/arreglo_tfmini_s.yaml` y `config/arreglo_tf_nova.yaml`. El modelo del arreglo y los mundos
`sala_vacia` / `prueba_pared` se **regeneran desde el YAML** cada vez que se usa el launch
(o a mano con `generar_modelo` / `generar_mundos`). `worlds/salon_objetos.sdf` es tuyo: la plantilla
solo se escribe si el archivo no existe.

```bash
ros2 run bat_slam_gz generar_modelo --config src/bat_slam_gz/config/arreglo_tfmini_s.yaml
ros2 run bat_slam_gz generar_mundos --config src/bat_slam_gz/config/arreglo_tfmini_s.yaml
```

El modelo queda en `models/arreglo_<sensor>/arreglo_lidar/` (girando) y
`models/arreglo_<sensor>/arreglo_lidar_fijo/` (giro detenido, lo usa `prueba_pared`). Ambos se
instancian con el nombre `arreglo_lidar`, así que los tópicos son los mismos.

## Simular

```bash
ros2 launch bat_slam_gz simulacion.launch.py config:=tfmini_s mundo:=sala_vacia rviz:=true
# sin ventanas, cierra solo al guardar las vueltas:
ros2 launch bat_slam_gz simulacion.launch.py config:=tf_nova mundo:=prueba_pared gui:=false rviz:=false salir:=true
# otra reducción (no toca el YAML):
ros2 launch bat_slam_gz simulacion.launch.py config:=tf_nova mundo:=salon_objetos reduccion:=min salir:=true
```

Lanzado a mano, cada vuelta se guarda en `resultados/pruebas/<sensor>_<mundo>[_<reduccion>]/vuelta_XXX.npz`
(así no se pisan las corridas entregadas). Los scripts `correr_*.sh` pasan `resultados:=<paquete>/resultados`
y escriben en `resultados/<sensor>_<mundo>…/`. Ojo: cada corrida borra los `vuelta_*.npz` de su carpeta al
empezar; usa `etiqueta:=<nombre>` para no pisar una prueba anterior.

### Ver el mundo y el arreglo en Gazebo

`gui:=true` (por defecto) abre Gazebo; en WSL la ventana aparece en Windows. El arreglo es chico (mástil
gris y placa naranja en el eje): en el panel *Entity Tree*, clic derecho en `arreglo_lidar` → *Move to*.
Para ver los rayos: menú ⋮ (arriba a la derecha) → *Visualize Lidar* → tópico `/arreglo/sNN`. RViz
muestra la nube 3D armándose (`/arreglo/nube_parcial`) y la imagen completa (`/arreglo/nube`).

### Editar parámetros y mundos

- **Parámetros:** `config/arreglo_*.yaml`. Los cambios valen en el siguiente launch, sin recompilar
  (`--symlink-install`). Un YAML nuevo necesita `colcon build` una vez, o pásalo con su ruta completa.
  Si cambias la geometría, la sección `esperado` (Python) deja de corresponder: vuelve a correr
  `simulacion_arreglo.py` o no compares contra ella.
- **Mundos:** `sala_vacia.sdf` y `prueba_pared.sdf` se **regeneran** en cada launch (no los edites; sus
  medidas están en `generar_mundos.py` y el techo en `evaluacion.altura_techo_m`). `salon_objetos.sdf`
  es tuyo. Para un mundo nuevo, copia `salon_objetos.sdf` a `worlds/<nombre>.sdf`, cambia
  `<world name="<nombre>">` y lánzalo con `mundo:=<nombre>`.

### Servo de cabeceo (Paso 7)

La sección `cabeceo` del YAML define el servo y sus variantes (`guia`: 0°, +2°, +4°;
`amplio`: un abanico de distancia, −θ / 0 / +θ). Se activa desde el launch, sin tocar el YAML:

```bash
ros2 launch bat_slam_gz simulacion.launch.py config:=tfmini_s mundo:=salon_objetos cabeceo:=amplio
./scripts/correr_paso7.sh          # 8 corridas + resultados/PASO7_COMPARACION.md
```

Al empezar cada vuelta el ensamblador ordena la siguiente posición (orden `zigzag`: 0,1,2,2,1,0,…);
una imagen 3D (`vuelta_XXX.npz`) son K vueltas. El servo se mueve a `velocidad_deg_s` (supuesto:
400 °/s, escalado con `escala_tiempo`); cada medición guarda `cabeceo` (ángulo leído) y
`cabeceo_cmd` (consigna), y `evaluar` verifica la elevación de cada posición solo con el servo
asentado. Para una variante nueva, agrega una entrada en `cabeceo.variantes` de ambos YAML.
Las corridas van a `resultados/<sensor>_<mundo>_cab_<variante>/` y el modelo a
`models/arreglo_<sensor>_cab_<variante>/`.

## Evaluar

```bash
cd ~/Bat_SLAM/ws_batslam/src/bat_slam_gz
ros2 run bat_slam_gz evaluar --config config/arreglo_tfmini_s.yaml --mundo sala_vacia \
     --datos resultados/tfmini_s_sala_vacia
ros2 run bat_slam_gz evaluar --resumen resultados/      # -> resultados/TABLA_CORRIDAS.md
# todas las corridas del Paso 8 (sin ventanas) + evaluación:
./scripts/correr_corridas.sh
```

`resultados/RESUMEN.md` es el informe redactado (desviaciones, discrepancias e hipótesis);
`TABLA_CORRIDAS.md` es la tabla que genera `evaluar --resumen`.

## WSL2 (esta máquina)

- OpenGL por la NVIDIA: `/etc/profile.d/wsl_gpu.sh` exporta `GALLIUM_DRIVER=d3d12` y
  `MESA_D3D12_DEFAULT_ADAPTER_NAME=NVIDIA` (sin esto Mesa usa llvmpipe o la Intel HD 630).
- `/tmp` se borra cuando WSL apaga la distro; las pruebas van en `~/`.
- `textura_hd: true` en los YAML: ver `RESUMEN.md` (cuantización de gpu_lidar).

Salidas: `metricas.json`, `comparacion.md`, `vista_superior.png`, `corte_rz.png`, `histograma_error.png`.

## Reglas para `salon_objetos.sdf`

Solo `box`, `cylinder` y `sphere`; todos los modelos `static` y con nombre único; las esferas de
prueba se llaman `objetivo_*`. Las poses se pueden anidar (modelo → link → collision).
Incluye el arreglo con `<include><uri>model://arreglo_lidar</uri><name>arreglo_lidar</name></include>`.
