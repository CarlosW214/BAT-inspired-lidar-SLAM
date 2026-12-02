#!/usr/bin/env bash
# Paso 8 — corridas a entregar, sin ventanas, y evaluación de cada una.
#   ./correr_corridas.sh                 todas
#   ./correr_corridas.sh tfmini_s        solo un sensor
# Variables: TIMEOUT (s por corrida, 1800 por defecto), GUI=true para ver Gazebo.
set -uo pipefail
PKG="$(cd "$(dirname "$0")/.." && pwd)"
WS="$(cd "$PKG/../.." && pwd)"
set +u
source /opt/ros/jazzy/setup.bash
source "$WS/install/setup.bash"
set -u
cd "$PKG"
mkdir -p resultados
SOLO="${1:-}"

limpiar_gz() {
  # Un servidor de Gazebo huérfano de una corrida anterior publicaría en los mismos tópicos.
  if pgrep -f 'gz sim' > /dev/null; then
    echo "   (cerrando procesos de gz que seguían vivos)"
    pkill -INT -f 'gz sim'; sleep 3; pkill -KILL -f 'gz sim'; sleep 1
  fi
}

correr() {
  local cfg=$1 mundo=$2 red=${3:-}
  [ -n "$SOLO" ] && [ "$SOLO" != "$cfg" ] && return 0
  limpiar_gz
  local etiqueta="${cfg}_${mundo}${red:+_$red}"
  local args=(config:="$cfg" mundo:="$mundo" gui:="${GUI:-false}" rviz:=false salir:=true resultados:="$PKG/resultados")
  [ -n "$red" ] && args+=(reduccion:="$red")
  echo ">> $(date +%H:%M:%S) simulando $etiqueta"
  timeout "${TIMEOUT:-1800}" ros2 launch bat_slam_gz simulacion.launch.py "${args[@]}" \
      > "resultados/log_${etiqueta}.txt" 2>&1
  echo "   launch terminó (código $?); $(grep -c 'vuelta [0-9]*:' "resultados/log_${etiqueta}.txt") vueltas en el log"
  ros2 run bat_slam_gz evaluar --config "config/arreglo_${cfg}.yaml" --mundo "$mundo" \
      --datos "resultados/${etiqueta}" > "resultados/log_eval_${etiqueta}.txt" 2>&1 \
      && echo "   evaluado -> resultados/${etiqueta}/comparacion.md" \
      || echo "   ERROR al evaluar (ver resultados/log_eval_${etiqueta}.txt)"
}

for mundo in prueba_pared sala_vacia salon_objetos; do correr tfmini_s "$mundo"; done
for mundo in prueba_pared sala_vacia; do correr tf_nova "$mundo"; done
for red in min media media_ponderada; do correr tf_nova salon_objetos "$red"; done
ros2 run bat_slam_gz evaluar --resumen resultados/ > /dev/null && echo ">> resultados/TABLA_CORRIDAS.md"
