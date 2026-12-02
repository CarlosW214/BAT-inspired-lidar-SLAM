#!/usr/bin/env bash
# Paso 7 — servo de cabeceo: variantes `guia` y `amplio` (config/*.yaml -> cabeceo.variantes),
# ambos sensores, en sala_vacia y salon_objetos, sin ventanas; evalúa cada corrida y arma
# resultados/PASO7_COMPARACION.md contra las corridas sin cabeceo del Paso 8.
#   ./correr_paso7.sh                 todo
#   ./correr_paso7.sh tf_nova         solo un sensor
#   ./correr_paso7.sh tf_nova amplio  solo una variante
# Variables: TIMEOUT (s por corrida, 1800 por defecto), GUI=true para ver Gazebo.
set -uo pipefail
PKG="$(cd "$(dirname "$0")/.." && pwd)"
WS="$(cd "$PKG/../.." && pwd)"
set +u
[ -f /etc/profile.d/wsl_gpu.sh ] && . /etc/profile.d/wsl_gpu.sh     # WSL2: OpenGL por la GPU NVIDIA
source /opt/ros/jazzy/setup.bash
source "$WS/install/setup.bash"
set -u
cd "$PKG"
mkdir -p resultados
SOLO_CFG="${1:-}"
SOLO_VAR="${2:-}"

limpiar_gz() {
  if pgrep -f 'gz sim' > /dev/null; then
    echo "   (cerrando procesos de gz que seguían vivos)"
    pkill -INT -f 'gz sim'; sleep 3; pkill -KILL -f 'gz sim'; sleep 1
  fi
}

correr() {
  local cfg=$1 mundo=$2 var=$3
  [ -n "$SOLO_CFG" ] && [ "$SOLO_CFG" != "$cfg" ] && return 0
  [ -n "$SOLO_VAR" ] && [ "$SOLO_VAR" != "$var" ] && return 0
  limpiar_gz
  local etiqueta="${cfg}_${mundo}_cab_${var}"
  echo ">> $(date +%H:%M:%S) simulando $etiqueta"
  timeout -s INT -k 30 "${TIMEOUT:-1800}" ros2 launch bat_slam_gz simulacion.launch.py config:="$cfg" mundo:="$mundo" \
      cabeceo:="$var" gui:="${GUI:-false}" rviz:=false salir:=true resultados:="$PKG/resultados" > "resultados/log_${etiqueta}.txt" 2>&1
  echo "   launch terminó (código $?); $(grep -c 'vuelta [0-9]*:' "resultados/log_${etiqueta}.txt") imágenes en el log"
  # corrida completa (todas las imágenes) y una sola imagen 3D (= K vueltas, mismo tiempo que 3 vueltas sin cabeceo)
  ros2 run bat_slam_gz evaluar --config "config/arreglo_${cfg}.yaml" --mundo "$mundo" \
      --datos "resultados/${etiqueta}" > "resultados/log_eval_${etiqueta}.txt" 2>&1 \
      && ros2 run bat_slam_gz evaluar --config "config/arreglo_${cfg}.yaml" --mundo "$mundo" --vueltas 0 \
         --datos "resultados/${etiqueta}" --salida "resultados/${etiqueta}/una_imagen" >> "resultados/log_eval_${etiqueta}.txt" 2>&1 \
      && echo "   evaluado -> resultados/${etiqueta}/comparacion.md" \
      || echo "   ERROR al evaluar (ver resultados/log_eval_${etiqueta}.txt)"
}

for cfg in tfmini_s tf_nova; do
  for var in guia amplio; do
    for mundo in sala_vacia salon_objetos; do correr "$cfg" "$mundo" "$var"; done
  done
done
ros2 run bat_slam_gz evaluar --comparar-cabeceo resultados/ > /dev/null && echo ">> resultados/PASO7_COMPARACION.md"
ros2 run bat_slam_gz evaluar --resumen resultados/ > /dev/null && echo ">> resultados/TABLA_CORRIDAS.md"
