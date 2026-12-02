# Validación en Gazebo del arreglo LiDAR — Objetivo específico 1

**Fecha:** 2026-11-09 · **Plataforma:** Ubuntu 24.04 (WSL2) · ROS 2 Jazzy · Gazebo Sim 8.15.0 (Harmonic),
OpenGL 4.6 sobre NVIDIA GTX 1660 SUPER (Mesa d3d12) · **Guía:** `Protocolo/Setup_gazebo.txt`.

Configuraciones: `config/arreglo_tfmini_s.yaml` y `config/arreglo_tf_nova.yaml`, con los ángulos, la
altura y los resultados esperados de la rodilla del frente de Pareto de `simulacion_arreglo.py`.
Cada corrida del Paso 8 tiene 3 vueltas completas; las del Paso 7 (cabeceo), 3 imágenes 3D de 3 vueltas
cada una. La tabla automática de todas las corridas está en `TABLA_CORRIDAS.md`, la del Paso 7 en
`PASO7_COMPARACION.md`, y el detalle de cada una en `<corrida>/comparacion.md` y `metricas.json`.

## 1. Criterios de aceptación

| Paso | Criterio | TFmini-S | TF-Nova |
|---|---|---|---|
| 0 | `gz sim --version` 8.x y `shapes.sdf` con ventana | ✓ 8.15.0, render por GPU | ✓ |
| 1 | `colcon build` sin errores; paquete listado | ✓ | ✓ |
| 2 | `gz sdf -k` sin errores; el cabezal gira; 15 tópicos `/arreglo/sNN/points` | ✓ | ✓ |
| 3 | Los 3 mundos cargan sin errores | ✓ | ✓ |
| 3 | Pared a 3.00 ± 0.03 m (reducción `min`, sin ruido) | ✓ s01: **2.9993 m** (ver §4.5) | ✓ s01: **2.9999 m** |
| 4 | `points` a ≈ f_s'; `/clock` y joint state publicados | ✓ 50.0 Hz | ✓ 90.8 Hz (§5.8) |
| 5 | Anillos concéntricos en piso y techo (RViz) | ✓ | ✓ |
| 5 | Elevación de cada sensor = YAML ± 0.1° | ✓ poses de Gazebo: Δ = 0.0000° en los 15; medida en piso y techo: \|Δ\| ≤ 0.038° | ✓ \|Δ\| ≤ 0.005° |
| 6 | \|cobertura_gz − cobertura_py\| ≤ 3 p.p. (propuesto) | ✓ 0.815 vs 0.794 (+2.0 p.p.) | **✗ 0.541 vs 0.344 (+19.7 p.p.)**, ver §4.1 |
| 6 | \|piso_gz − piso_py\| ≤ 0.10 m (propuesto) | ✓ 1.471 vs 1.486 m | ✓ 0.966 vs 0.973 m |
| 7 | Servo de cabeceo (opcional): Paso 5 en cada posición, variantes `guia` y `amplio` | ✓ \|Δ\| ≤ 0.038° en las 6 posiciones (§7) | ✓ \|Δ\| ≤ 0.035° en las 6 posiciones (§7) |
| 8 | Corridas a entregar, ≥ 3 vueltas | ✓ 3 corridas | ✓ 5 corridas (salón con las 3 reducciones) |

Todas las corridas son íntegras: 379 (TFmini-S) y 382 (TF-Nova) mediciones por sensor y por vuelta,
sin nubes descartadas y sin errores.

## 2. Python vs Gazebo en `sala_vacia`

| Métrica | TFmini-S Python | TFmini-S Gazebo | TF-Nova Python | TF-Nova Gazebo |
|---|---|---|---|---|
| Cobertura volumétrica (vóxel 5 cm) | 0.794 | 0.815 | 0.344 | 0.541 |
| Cobertura de la zona cercana (r ≤ 2 m, z ≤ 0.5 m) | 0.741 | 0.997 | 0.333 | 0.997 |
| Piso visible desde [m], huella del haz desde la cara del sensor | 1.486 | 1.471 | 0.973 | 0.966 |
| Techo visible desde [m], ídem | 4.677 | 4.674 | 5.920 | 5.920 |
| Error de mapa: media / RMSE / % ≤ 10 cm | — | 1.9 cm / 2.5 cm / 99.5 % | — | 2.9 cm / 6.2 cm / 95.5 % |

Las distancias de piso y techo no dependen de la discretización y coinciden con Python en ≤ 1.5 cm en
ambos sensores. Esto valida la geometría del arreglo: alturas, ángulos, signo del pitch y apertura del
haz. El residuo entre la distancia medida por cada sub-rayo y la distancia esperada por trazado
analítico sobre el mundo tiene una mediana de 5 mm (TFmini-S) y 1.5 mm (TF-Nova).

## 3. `salon_objetos`: error de mapa y esferas de prueba de 10 cm a 6 m

| Corrida | Reducción | Media | RMSE | P95 | % ≤ 10 cm | Esferas detectadas |
|---|---|---|---|---|---|---|
| TFmini-S | media_ponderada (YAML) | 3.3 cm | 7.5 cm | 11.6 cm | 94.7 % | 0/4 |
| TFmini-S, recalculada fuera de línea* | min | 4.6 cm | — | — | 91.5 % | **4/4** |
| TFmini-S, recalculada fuera de línea* | media | 3.6 cm | — | — | 93.5 % | 0/4 |
| TF-Nova | min | 12.8 cm | 17.9 cm | 37.2 cm | 54.1 % | 1/4 (h = 0.5 m) |
| TF-Nova | media | 6.5 cm | 13.4 cm | 26.5 cm | 81.5 % | 1/4 (h = 1.5 m) |
| TF-Nova | media_ponderada | 7.6 cm | 15.6 cm | 33.9 cm | 79.5 % | 1/4 (h = 0.5 m) |

\* Misma simulación; solo cambia la reducción, calculada a partir de los sub-rayos crudos guardados
(`evaluar --reduccion`, o `scripts/diagnostico.py esferas`).

## 4. Discrepancias e hipótesis (no se ajustó nada para forzar coincidencias)

### 4.1 La cobertura volumétrica depende del tamaño del vóxel

La métrica de la guía marca como "visto" cada vóxel que atraviesa algún sub-rayo. Con el mismo
conjunto de rayos de Gazebo, una vuelta da:

| | Python | vóxel 5 cm | vóxel 2.5 cm |
|---|---|---|---|
| TFmini-S | 0.794 | 0.811 | 0.501 |
| TF-Nova | 0.344 | 0.537 | 0.297 |

Hipótesis, consistente con los datos:

- Con vóxel de 5 cm la métrica sobrestima. Los huecos angulares entre haces miden menos de 5 cm hasta
  varios metros y quedan "rellenos". El TF-Nova tiene huecos de hasta 0.95° entre haces de 1°, y su
  cobertura en Python (34 %) está dominada por esos huecos; de ahí los +19.7 p.p.
- Con vóxel de 2.5 cm la métrica subestima. A distancia aparecen los huecos entre los sub-rayos
  discretos: 5 filas en el TFmini-S, solo 2 en el TF-Nova (en los bordes ±0.5° del haz).
- Python evalúa el haz como cuña continua con celdas de 2 cm, así que su valor queda entre ambos.

Conclusión: el acuerdo de 2 p.p. del TFmini-S a 5 cm es en parte coincidencia, y el fallo del TF-Nova
viene del método, no de la geometría de Gazebo. El criterio de 3 p.p. con esta métrica no discrimina;
el usuario debe decidir el criterio definitivo (la guía lo marca como "propuesto").

### 4.2 Zona cercana: 0.997 en Gazebo contra 0.741 / 0.333 en Python

Los sensores están separados 2 cm en vertical, de modo que entre haces contiguos quedan cuñas ciegas
de ≤ 2 cm que se cierran a unos 5.7 m (TFmini-S). Python las resuelve con celdas de 2 cm; el vóxel de
5 cm no. Es el mismo mecanismo de §4.1.

### 4.3 Esferas de 10 cm, TFmini-S: el resultado lo decide la reducción

Hay sub-rayos que tocan las 4 esferas, en 9–18 mediciones cada una, pero cada esfera ocupa solo el
6–16 % del haz. Con `media` y `media_ponderada` domina la pared del fondo y el punto reducido cae a
0.4–2.4 m de la esfera. Con `min` (primer retorno) se detectan las 4. El comportamiento real del
TFmini-S se debe determinar experimentalmente, como indica la guía.

### 4.4 Esferas de 10 cm, TF-Nova: se confirma la predicción de Python

Ningún sub-rayo tocó la esfera a 1.0 m de altura: cae en un hueco entre haces. Python predijo
"objeto que se cuela a 6 m: 9.97 cm". Las otras esferas ocupan alrededor del 3 % de la línea de 14°,
así que ninguna reducción las aísla. Además, `min` reconstruye el retorno sobre el eje central aunque
venga del borde de la línea (±7°). Eso explica el error de mapa grande (Python: error angular en el
peor caso a 6 m de 73.7 cm).

### 4.5 Criterio de la pared con el TFmini-S

El sensor más cercano a 0° es s00 (−0.81°), cuyo haz abarca de −1.96° a +0.34°. Ve el piso a 1.49 m
antes que la pared: es el "piso visible desde 1.486 m" del diseño. Con `min` nunca puede reportar
3.00 m. Por decisión del usuario, el criterio se evalúa en el sensor más cercano a 0° cuyo haz no toca
el piso antes de la pared, que es s01 (1.23°): 2.9993 m.

## 5. Desviaciones respecto de la guía

1. **Plataforma WSL2 en lugar de la VM** (decisión del usuario). La VM VirtualBox `Ubuntu_nkvd_d` no
   arrancaba el escritorio con el kernel 7.0 y corría en "modo caracol" por la Integridad de memoria
   de Windows. En WSL hay que exportar `GALLIUM_DRIVER=d3d12` y
   `MESA_D3D12_DEFAULT_ADAPTER_NAME=NVIDIA` (en `/etc/profile.d/wsl_gpu.sh`) para que OpenGL use la
   NVIDIA.
2. **`textura_hd: true`** (aprobado por el usuario; ver §6). Se renderizan 513 columnas (TFmini-S) y
   519 (TF-Nova) en vez de `rayos_h`, y el ensamblador conserva exactamente la rejilla nominal
   `rayos_h × rayos_v`.
3. **`<gz_frame_id>`** en lugar de `<frame_id>`. Ninguno de los dos es SDF estándar (ambos dan
   advertencia, no error), y es el que lee gz-sensors 8.
4. **Estructura de modelos:** `models/arreglo_<sensor>/arreglo_lidar/` (girando) y
   `.../arreglo_lidar_fijo/` (giro detenido, para `prueba_pared`). Los mundos incluyen
   `model://arreglo_lidar` y no dependen del sensor; el launch apunta `GZ_SIM_RESOURCE_PATH` al
   sensor elegido.
5. **Plantilla de `salon_objetos`:** la guía pide un aula de 8 × 7 m con el arreglo al centro y
   esferas a 6 m del eje, pero la esquina queda a 5.32 m. Se conservaron el aula de 8 × 7 m y las
   esferas a 6 m, con el eje a 1.5 m de la pared −x.
6. **Valores del YAML que no venían de Python:**
   - TFmini-S a 500 Hz (como `f_max` en Python; el ejemplo de la guía decía 1000 Hz).
   - `rev_s` por el criterio "objeto de 10 cm a 6 m" (decisión del usuario): 1.32 y 2.38 rev/s.
   - `sigma_m` del TF-Nova = 0.025 m: supuesto, tomando `exact` = 0.05 m como 2σ.
   - Claves añadidas `r_cerca_m`, `z_cerca_m` y `esperado.cobertura_zona_cercana`.
7. **Criterio de pared del TFmini-S:** evaluado en s01 (§4.5).
8. **Frecuencia efectiva del TF-Nova:** 90.8 Hz en lugar de 90 Hz. Gazebo dispara los sensores en
   pasos de física de 1 ms (382 mediciones por vuelta en vez de 378). El efecto es despreciable.
9. **Robustez añadida:**
   - Al cerrar, el launch mata el servidor de Gazebo (quedaba huérfano y contaminaba la corrida
     siguiente).
   - El ensamblador descarta las nubes cuya rejilla no corresponde al YAML.

## 6. Hallazgo sobre Gazebo Harmonic: cuantización de `gpu_lidar`

`Ogre2GpuRays::ConfigureCamera` (gz-rendering 8) dimensiona la textura de profundidad como
`clamp(nextPow2(max(rayos_h, rayos_v)), 128, 1024)` px por cara de cubemap (90°). Con la rejilla 5×5
de la guía queda en 128 px, unos 0.9° por píxel. Medido:

| Render | Error de elevación por rayo | s00 TFmini-S, piso (esperado 1.491 m) |
|---|---|---|
| 5×5 (guía) | hasta ±0.448°; 41 filas dan solo 4 rangos distintos | 1.358 m |
| 5×513 (`textura_hd`) | ≤ 0.056° (límite de Gazebo) | 1.473 m |

En paredes (incidencia normal) no se nota (< 1 mm). En piso y techo (incidencia rasante) mueve los
puntos decenas de centímetros, y habría aparecido como una discrepancia falsa con Python. El costo es
nulo: RTF ≈ 0.91 con y sin `textura_hd`. Ningún elemento SDF controla la textura directamente.

## 7. Paso 7 — servo de cabeceo

### 7.1 Implementación

- **Dos variantes** en `cabeceo.variantes` de ambos YAML (decisión del usuario: correr las dos para
  compararlas). Los valores base no cambian (`activo: false`) y el modelo sin cabeceo es idéntico,
  byte a byte, al del Paso 8.
  - `guia`: 0°, +2°, +4° (los valores por defecto de la guía).
  - `amplio`: paso = ancho del abanico de haces (θ_max − θ_min + fov_v), centrado en 0°:
    −31.67°, 0°, +31.67° (TFmini-S) y −26.78°, 0°, +26.78° (TF-Nova). Se calcula desde el YAML.
- Se activan desde el launch con `cabeceo:=guia` o `cabeceo:=amplio`. Corridas en
  `resultados/<sensor>_<mundo>_cab_<variante>/`; todo el Paso 7 con `./scripts/correr_paso7.sh`.
- Al empezar cada vuelta (detectado en el joint state, sin esperar a procesar las nubes) el
  ensamblador ordena la posición siguiente, en **orden zigzag** (0, 1, 2, 2, 1, 0, …): nunca hay un
  retorno de dos pasos. Una imagen 3D (`vuelta_XXX.npz`) son K = 3 vueltas.
- **Velocidad del servo: 400 °/s, supuesto** (servo tipo MG996R, ~0.15 s/60°), escalada con
  `escala_tiempo`. En gz-sim 8 el `JointPositionController` con `use_velocity_commands` mueve la
  articulación a velocidad constante `cmd_max`; sin `cmd_max` el salto sería instantáneo.
- Cada medición guarda `cabeceo` (ángulo leído de la articulación, con el que se ubica el punto) y
  `cabeceo_cmd` (consigna). Se descartan las mediciones anteriores a que el servo llegue a la
  posición inicial.
- En los modelos con cabeceo el mástil se acorta (calculado desde el YAML): con la columna inclinada
  hacia abajo, los sensores inferiores quedan detrás del eje y sus rayos lo rozaban.

### 7.2 Criterio de aceptación (el del Paso 5 en cada posición)

`sala_vacia`, solo mediciones con el servo asentado, elevación esperada = θ_i + posición ordenada:

| Sensor | Variante | Posiciones | Error máx. por posición [°] | Sensores verificados | ±0.1° |
|---|---|---|---|---|---|
| TFmini-S | guía | 0 / +2 / +4° | 0.038 / 0.026 / 0.026 | 9 / 9 / 10 de 15 | ✓ |
| TFmini-S | amplio | −31.67 / 0 / +31.67° | 0.035 / 0.038 / 0.027 | 15 / 9 / 15 de 15 | ✓ |
| TF-Nova | guía | 0 / +2 / +4° | 0.005 / 0.002 / 0.002 | 8 / 8 / 8 de 15 | ✓ |
| TF-Nova | amplio | −26.78 / 0 / +26.78° | 0.035 / 0.005 / 0.004 | 15 / 8 / 15 de 15 | ✓ |

Ningún sub-rayo imposible. "Verificados" son los sensores con impactos en piso o techo; los demás
solo tocan las paredes a 8 m. Sin cabeceo eran 9/15 y 8/15 (el resto se verificó con las poses de
Gazebo, §1). Con la variante amplia, por primera vez los 15 sensores se verifican con distancias
medidas. En `salon_objetos` la prueba también cumple en todas las posiciones (error ≤ 0.058°).

**Ajuste del evaluador.** En `salon_objetos`, 22 sub-rayos de la posición alta de `amplio` (de unos
460 000) salían como "imposibles". Todos tocaban el borde del poste: su punto medido queda a ≤ 2 mm de
la superficie del poste, pero el trazado con la dirección nominal pasaba rozándolo y esperaba el
techo. Ahora un sub-rayo cuenta como **ocluido** (y no entra en la estimación) solo si su punto medido
cae a < 1 cm de **otro** modelo antes del impacto esperado. Un signo invertido sigue saliendo como
imposible, porque su punto medido no cae sobre ninguna superficie. Hay de 0 a 28 ocluidos por
posición. En `sala_vacia` no cambia nada: la corrida de control dio los mismos números.

### 7.3 Comparación a igual tiempo de medición (3 vueltas)

Sin cabeceo: las 3 vueltas del Paso 8. Con cabeceo: la primera imagen 3D (3 vueltas, una por
posición). Tabla completa en `PASO7_COMPARACION.md`.

| Sensor | Servo | Imagen 3D tarda | Cobertura | Piso desde | Techo desde | En movimiento | Error medio (salón) | % ≤ 10 cm | Esferas: 3 vueltas / 9 vueltas |
|---|---|---|---|---|---|---|---|---|---|
| TFmini-S | sin cabeceo | 0.76 s | 0.815 | 1.47 m | 4.67 m | — | 3.3 cm | 94.7 % | 0/4 / 0/4 |
| TFmini-S | guía | 2.27 s | 0.872 | 1.47 m | 4.00 m | 0.5 % | 3.4 cm | 94.4 % | 0/4 / 0/4 |
| TFmini-S | amplio | 2.27 s | **0.971** | **0.08 m** | **1.46 m** | 7.0 % | 2.1 cm | 97.7 % | 0/4 / 0/4 |
| TF-Nova | sin cabeceo | 0.42 s | 0.541 | 0.97 m | 5.92 m | — | 7.6 cm | 79.5 % | 1/4 / 1/4 |
| TF-Nova | guía | 1.26 s | 0.756 | 0.97 m | 4.95 m | 0.9 % | 8.1 cm | 78.2 % | 1/4 / **2/4** |
| TF-Nova | amplio | 1.26 s | **0.814** | **0.10 m** | **2.15 m** | 10.6 % | 4.2 cm | 89.3 % | 0/4 / 0/4 |

Cobertura de elevación exacta (unión de los conos de los haces, sin vóxeles):

| Sensor | Servo | Banda [°] | Grados cubiertos | Hueco máximo entre haces |
|---|---|---|---|---|
| TFmini-S | sin / guía / amplio | 31.7 / 35.7 / 95.0 | 31.7 / 35.7 / 95.0 (100 %) | 0° en las tres |
| TF-Nova | sin / guía / amplio | 26.8 / 30.8 / 80.3 | 15.0 / 21.2 / 45.0 (56 / 69 / 56 %) | 0.95 / 0.92 / 0.95° |

### 7.4 Lectura

1. **`amplio` es el que cambia el mapa.** Con el mismo tiempo de medición:
   - La cobertura sube 15.6 p.p. (TFmini-S) y 27.3 p.p. (TF-Nova).
   - El piso se ve desde 8–10 cm del sensor, antes desde 1.47 / 0.97 m.
   - El techo se ve desde 1.46 / 2.15 m, antes desde 4.67 / 5.92 m.
   - El error medio del salón baja (3.3 → 2.1 cm; 7.6 → 4.2 cm) porque más puntos caen en el piso y el
     techo cercanos, no porque cada medición sea más precisa.
2. **`guia` depende del sensor.**
   - En el TFmini-S los haces ya se tocan (2.3° de FoV con unos 2.1° de separación). Correr el
     abanico 2° y 4° solo agrega 4° arriba (+5.7 p.p. de cobertura).
   - En el TF-Nova (1.0° de FoV con 1.6–1.95° de separación) los haces corridos caen en parte en los
     huecos: los grados cubiertos pasan de 15.0 a 21.2 y la cobertura de 0.541 a 0.756. El hueco
     máximo sigue en 0.92°.
   - Por eso, en la corrida completa, el TF-Nova detecta la esfera de 1.0 m (3 puntos). Sin cabeceo
     esa esfera caía en un hueco entre haces (§4.4).
3. **Costos.**
   - Una imagen 3D tarda 3 vueltas: 2.27 s (TFmini-S) y 1.26 s (TF-Nova), contra 0.76 / 0.42 s sin
     cabeceo.
   - Mediciones con el servo en movimiento: 0.5 / 0.9 % con `guia` y 7.0 / 10.6 % con `amplio`. El
     paso de 31.67° tarda 79 ms (10 % de una vuelta del TFmini-S); el de 26.78°, 67 ms (16 % de una
     vuelta del TF-Nova).
   - Esas mediciones quedan bien ubicadas porque se usan con el ángulo leído de la articulación. En
     `sala_vacia`, error medio asentado vs en movimiento: 1.47 vs 1.64 cm (TFmini-S) y 1.52 vs
     2.28 cm (TF-Nova).
   - Con `amplio`, solo una de cada tres vueltas mira al horizonte. A igual tiempo hay un tercio de
     las mediciones a la altura de las esferas de prueba, y el TF-Nova pasa de 1/4 a 0/4. El
     TFmini-S no detecta ninguna en ninguna variante, por la reducción (§4.3).
4. **Para el robot en movimiento** (no simulado aquí): con cabeceo una imagen 3D completa tarda
   3 veces más. La corrección por movimiento de cada punto (con su `t`, `psi` y `cabeceo`) será más
   importante.

## 8. Pendiente / decisiones del usuario

- **Criterio definitivo de cobertura.** Con vóxeles la métrica no converge (§4.1). Una alternativa
  comparable con Python sería una prueba "centro del vóxel dentro del cono del haz".
- **Modelo de reducción real** de cada sensor (§4.3); se determinará experimentalmente.
- **Servo de cabeceo:** elegir la variante, o una intermedia, y definir el servo real (rango y
  velocidad; los 400 °/s son un supuesto, §7.1).
- **`sigma_m` del TF-Nova:** supuesto (§5.6).

## 9. Reproducir (en WSL)

```bash
cd ~/Bat_SLAM/ws_batslam && colcon build --symlink-install && source install/setup.bash
cd src/bat_slam_gz && ./scripts/correr_corridas.sh                     # Paso 8 completo (~10 min)
./scripts/correr_paso7.sh                                              # Paso 7 completo (~40 min)
ros2 launch bat_slam_gz simulacion.launch.py config:=tfmini_s mundo:=salon_objetos cabeceo:=amplio
ros2 launch bat_slam_gz simulacion.launch.py config:=tfmini_s mundo:=sala_vacia   # con Gazebo y RViz
python3 scripts/diagnostico.py esferas ; python3 scripts/diagnostico.py voxel     # §4.1, §4.3, §4.4
```
