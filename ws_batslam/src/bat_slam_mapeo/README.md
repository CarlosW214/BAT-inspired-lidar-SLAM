# bat_slam_mapeo — pruebas de mapeo 3D con el arreglo LiDAR

Copia de `bat_slam_gz` (la versión de la tesis, que no se toca) para explorar los límites del arreglo
como escáner 3D. Mismo funcionamiento; se lanza con `bat_slam_mapeo` en lugar de `bat_slam_gz`.

Escenario de partida (`config/arreglo_*.yaml`): trípode a 1.4 m en el centro del salón (2.5, 0),
ángulos de la tesis, servo de cabeceo.

## Qué agrega respecto de la tesis

- **Posiciones del servo más flexibles** (`cabeceo` en el YAML):
  - `subpasos: M` + `subpaso_deg: auto|número`: cada posición se repite M veces corrida; con `auto`
    (separación media entre haces / M) las filas de haces quedan M veces más densas.
  - `posiciones_deg: [lista]`: posiciones explícitas.
  - Variantes listas: `amplio` (5 abanicos, −65° a +93°), `amplio_x3` (15 posiciones, filas cada
    0.7°), `amplio_x5` (25 posiciones, filas cada 0.42°), `guia`.
- **Métricas de mapeo** (`evaluar`, en mundos con piso/techo/paredes que no sean `sala_vacia`):
  - **Completitud**: fracción del área de las superficies reales con algún punto a ≤ 2 / 5 / 10 cm
    (total, piso-techo-paredes, objetos, y por objeto).
  - **Puntos/m²** de superficie, puntos y tiempo por imagen 3D.
  - **Cobertura** recortada al interior de la sala (el eje ya no está centrado en el cilindro).
- `evaluar --comparar-mapeo resultados/` → `resultados/MAPEO_COMPARACION.md`.
- `scripts/correr_densidad.sh`: corre y compara las variantes de densidad.

## Uso

```bash
cd ~/Bat_SLAM/ws_batslam/src/bat_slam_mapeo
ros2 launch bat_slam_mapeo simulacion.launch.py config:=tfmini_s mundo:=salon_objetos cabeceo:=amplio_x3
ros2 run bat_slam_mapeo evaluar --config config/arreglo_tfmini_s.yaml --mundo salon_objetos \
     --datos resultados/pruebas/tfmini_s_salon_objetos_cab_amplio_x3
./scripts/correr_densidad.sh                 # no / amplio / amplio_x3 / amplio_x5, 3 imágenes cada una
```

Corridas a mano → `resultados/pruebas/`; el script escribe en `resultados/`. Una imagen 3D con K
posiciones tarda K vueltas (K / rev_s segundos en el dispositivo real).

No edites el mundo desde la ventana de Gazebo durante una corrida que vayas a evaluar: insertar,
mover o borrar objetos cambia lo que miden los sensores, y `evaluar` solo conoce el `.sdf`.
