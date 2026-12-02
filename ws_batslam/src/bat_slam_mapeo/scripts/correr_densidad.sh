#!/usr/bin/env bash
# Mapeo 3D — densidad vs tiempo: el mismo arreglo (trípode, centro del salón) con distintas
# distribuciones de posiciones del servo.  Sin ventanas; evalúa cada corrida (una imagen y todas)
# y arma resultados/MAPEO_COMPARACION.md.
#   ./correr_densidad.sh                      TFmini-S, variantes: no amplio amplio_x3 amplio_x5
#   ./correr_densidad.sh tf_nova              otro sensor
#   ./correr_densidad.sh tfmini_s "amplio_x3" solo algunas variantes
# Variables: IMAGENES (3 por defecto), MUNDO (salon_objetos), TIMEOUT (s por corrida), GUI=true.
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
CFG="${1:-tfmini_s}"
VARIANTES="${2:-no amplio amplio_x3 amplio_x5}"
MUNDO="${MUNDO:-salon_objetos}"
IMAGENES="${IMAGENES:-3}"

limpiar_gz() {
  if pgrep -f 'gz sim' > /dev/null; then
    echo "   (cerrando procesos de gz que seguían vivos)"
    pkill -INT -f 'gz sim'; sleep 3; pkill -KILL -f 'gz sim'; sleep 1
  fi
}

for var in $VARIANTES; do
  limpiar_gz
  if [ "$var" = "no" ]; then etiqueta="${CFG}_${MUNDO}"; else etiqueta="${CFG}_${MUNDO}_cab_${var}"; fi
  echo ">> $(date +%H:%M:%S) simulando $etiqueta ($IMAGENES imágenes)"
  timeout -s INT -k 30 "${TIMEOUT:-7200}" ros2 launch bat_slam_mapeo simulacion.launch.py config:="$CFG" mundo:="$MUNDO" \
      cabeceo:="$var" gui:="${GUI:-false}" rviz:=false salir:=true vueltas:="$IMAGENES" \
      resultados:="$PKG/resultados" > "resultados/log_${etiqueta}.txt" 2>&1
  echo "   launch terminó (código $?); $(grep -c 'vuelta [0-9]*:' "resultados/log_${etiqueta}.txt") imágenes en el log"
  ros2 run bat_slam_mapeo evaluar --config "config/arreglo_${CFG}.yaml" --mundo "$MUNDO" \
      --datos "resultados/${etiqueta}" > "resultados/log_eval_${etiqueta}.txt" 2>&1 \
    && ros2 run bat_slam_mapeo evaluar --config "config/arreglo_${CFG}.yaml" --mundo "$MUNDO" --vueltas 0 --cobertura \
      --datos "resultados/${etiqueta}" --salida "resultados/${etiqueta}/una_imagen" >> "resultados/log_eval_${etiqueta}.txt" 2>&1 \
    && echo "   evaluado -> resultados/${etiqueta}/comparacion.md" \
    || echo "   ERROR al evaluar (ver resultados/log_eval_${etiqueta}.txt)"
done
ros2 run bat_slam_mapeo evaluar --comparar-mapeo resultados/ > /dev/null && echo ">> resultados/MAPEO_COMPARACION.md"
