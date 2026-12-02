"""Nodo ROS 2: 15 sensores de un punto + ángulo de giro -> nube 3D.

Para cada mensaje /arreglo/sNN/points (rejilla rayos_h x rayos_v en el marco del
sensor):
  1. distancia de cada sub-rayo -> una sola distancia d según `reduccion`
     (min | media | media_ponderada) y ruido N(0, sigma_m) DESPUÉS de reducir;
  2. ψ(t) (y cabeceo) interpolando el joint state en el instante del mensaje;
  3. p = T_base · Rz(ψ) · [Ry(cabeceo)] · T_sensor_i · (d, 0, 0)  con la
     cinemática del YAML (no TF); también las puntas de cada sub-rayo;
  4. acumula una imagen 3D por vuelta (o por K vueltas con cabeceo), publica
     /arreglo/nube (frame world) y guarda resultados/<modelo>_<mundo>/vuelta_XXX.npz
"""
import glob
import json
import math
import os
import time

import numpy as np
import rclpy
from rclpy.clock import Clock, ClockType
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy, HistoryPolicy
from sensor_msgs.msg import JointState, PointCloud2, PointField
from sensor_msgs_py import point_cloud2
from std_msgs.msg import Float64, Header

from bat_slam_mapeo import comun

_DT = {PointField.FLOAT32: np.float32, PointField.FLOAT64: np.float64}


def _t(stamp):
    return stamp.sec + stamp.nanosec * 1e-9


def _xyz_de_nube(msg):
    """PointCloud2 -> (M,3) float64 respetando offsets / point_step."""
    campos = {f.name: f for f in msg.fields}
    n = msg.width * msg.height
    buf = np.frombuffer(bytes(msg.data), dtype=np.uint8)
    out = np.empty((n, 3))
    for k, c in enumerate('xyz'):
        f = campos[c]
        dt = np.dtype(_DT[f.datatype]).newbyteorder('>' if msg.is_bigendian else '<')
        idx = (np.arange(n) * msg.point_step + f.offset)[:, None] + np.arange(dt.itemsize)
        out[:, k] = buf[idx].copy().view(dt).ravel()
    return out


class Ensamblador(Node):
    def __init__(self):
        super().__init__('ensamblador_nube')
        p = self.declare_parameter
        ruta_cfg = p('config', '').value
        self.mundo = p('mundo', 'sala_vacia').value
        dir_res = p('resultados', '').value
        red = p('reduccion', '').value
        semilla = int(p('semilla', 0).value)
        vueltas = int(p('vueltas', 0).value)
        self.salir = bool(p('salir_al_terminar', False).value)
        self.fijo = bool(p('giro_fijo', False).value)
        etiqueta = p('etiqueta', '').value
        self.t_inicio = float(p('t_inicio', 1.0).value)
        cabeceo = p('cabeceo', '').value

        if not ruta_cfg:
            raise RuntimeError('Falta el parámetro "config"')
        self.cfg = comun.cargar_config(ruta_cfg, avisar=lambda m: self.get_logger().warn(m), cabeceo=cabeceo)
        s, d = self.cfg['sensor'], self.cfg['_derivado']
        self.n = d['n']
        self.modo = red or s['reduccion']
        if self.modo not in comun.REDUCCIONES:
            raise RuntimeError(f'reduccion inválida: {self.modo}')
        self.sigma = float(s['sigma_m'])
        self.rmin, self.rmax = float(s['rango_min_m']), float(s['rango_max_m'])
        self.vueltas_obj = vueltas or int(self.cfg['evaluacion']['vueltas_por_corrida'])
        cab = self.cfg['cabeceo']
        self.cab_activo = bool(cab['activo'])
        self.K = int(cab['pasos_K'])
        self.cab_var = cab['variante']
        self.rng = np.random.default_rng(semilla)

        if not dir_res:
            dir_res = os.path.join(comun.dir_paquete_desde_config(ruta_cfg), 'resultados')
        carpeta = (f"{d['slug']}_{self.mundo}" + (f'_{red}' if red else '') + (f'_cab_{self.cab_var}' if self.cab_var else '')
                   + (f'_{etiqueta}' if etiqueta else ''))
        self.dir_out = os.path.join(os.path.expanduser(dir_res), carpeta)
        os.makedirs(self.dir_out, exist_ok=True)
        viejos = glob.glob(os.path.join(self.dir_out, 'vuelta_*.npz'))
        for f in viejos:
            os.remove(f)
        if viejos:
            self.get_logger().info(f'Borré {len(viejos)} vuelta_*.npz de una corrida anterior en {self.dir_out}')

        # estado
        self.jt, self.jpsi, self.jcab = [], [], []
        self.pend = []                 # (t, sensor, xyz(M,3), W, H)
        self.psi0 = None
        self.t0 = None
        self.imagenes = {}             # idx -> lista de dicts
        self.sin_ret = {}              # idx -> conteo
        self.ultimo_idx = np.full(self.n, -1)
        # cabeceo: registro de consignas (t simulado, objetivo rad) y vuelta ya comandada
        obj0 = comun.objetivo_cabeceo(self.cfg, 0)
        self.cmd_t, self.cmd_val = [-math.inf], [obj0]
        self.vuelta_cmd = 0
        self.cmd_inicial_enviado = False
        self.t_listo = None if self.cab_activo else -math.inf   # servo asentado en la posición 0
        self.guardadas = 0
        self.descartadas_previas = 0
        self.dirs_cache = {}
        self.chequeo_orden = False
        self.terminado = False
        self.rejillas_ajenas = 0

        qos_s = QoSProfile(history=HistoryPolicy.KEEP_LAST, depth=2000, reliability=ReliabilityPolicy.RELIABLE)
        for i in range(self.n):
            self.create_subscription(PointCloud2, f'/arreglo/s{i:02d}/points',
                                     lambda m, i=i: self.cb_nube(i, m), qos_s)
        topico_js = f'/world/{self.mundo}/model/{comun.NOMBRE_MODELO}/joint_state'
        self.create_subscription(JointState, topico_js, self.cb_joint, qos_s)
        qos_lat = QoSProfile(history=HistoryPolicy.KEEP_LAST, depth=1,
                             reliability=ReliabilityPolicy.RELIABLE, durability=DurabilityPolicy.TRANSIENT_LOCAL)
        self.pub_nube = self.create_publisher(PointCloud2, '/arreglo/nube', qos_lat)
        self.pub_parcial = self.create_publisher(PointCloud2, '/arreglo/nube_parcial', 5)
        self.pub_cab = self.create_publisher(Float64, '/arreglo/cabeceo', 5) if self.cab_activo else None
        reloj = Clock(clock_type=ClockType.STEADY_TIME)
        self.create_timer(0.05, self.procesar, clock=reloj)
        self.create_timer(0.5, self.publicar_parcial, clock=reloj)

        with open(os.path.join(self.dir_out, 'meta.json'), 'w', encoding='utf-8') as f:
            json.dump({'config': os.path.abspath(ruta_cfg), 'modelo': s['modelo'], 'mundo': self.mundo,
                       'reduccion': self.modo, 'sigma_m': self.sigma, 'semilla': semilla,
                       'giro_fijo': self.fijo, 'cabeceo_activo': self.cab_activo, 'pasos_K': self.K,
                       'cabeceo_variante': self.cab_var, 'cabeceo_pos_deg': d['cabeceo_pos_deg'],
                       'cabeceo_orden': cab.get('orden'), 'cabeceo_velocidad_deg_s': cab.get('velocidad_deg_s'),
                       'f_s_sim_hz': d['f_s_sim'], 'rev_s_sim': d['rev_s_sim'],
                       'delta_az_deg': d['delta_az_deg'], 'vueltas_objetivo': self.vueltas_obj,
                       'creado': time.strftime('%Y-%m-%d %H:%M:%S')}, f, indent=2)
        self.get_logger().info(
            f"{s['modelo']} en '{self.mundo}': reduccion={self.modo}, sigma={self.sigma} m, "
            f"{'giro DETENIDO' if self.fijo else 'girando'} a {d['rev_s_sim']:.4g} rev/s simulados, "
            f"f_s'={d['f_s_sim']:.4g} Hz; guardo en {self.dir_out}")

    # ------------------------------------------------------------ callbacks
    def cb_joint(self, msg):
        try:
            k = msg.name.index('giro')
        except ValueError:
            return
        t = _t(msg.header.stamp)
        psi = float(msg.position[k])
        if self.jt and t <= self.jt[-1]:
            return
        if self.jpsi:                                       # desenvolver
            prev = self.jpsi[-1]
            psi = prev + math.remainder(psi - prev, 2 * math.pi)
        cab = 0.0
        if 'cabeceo' in msg.name:
            cab = float(msg.position[msg.name.index('cabeceo')])
        self.jt.append(t)
        self.jpsi.append(psi)
        self.jcab.append(cab)
        if self.cab_activo:
            self._servo(t, psi, cab)

    def _servo(self, t, psi, cab):
        """Al empezar cada vuelta (según ψ del joint state, sin esperar al proceso de
        nubes) ordena la posición de cabeceo de esa vuelta."""
        if not self.cmd_inicial_enviado:
            self.pub_cab.publish(Float64(data=self.cmd_val[0]))
            self.cmd_inicial_enviado = True
        if self.t_listo is None:
            if abs(cab - self.cmd_val[0]) < comun.TOL_CABECEO_RAD:
                self.t_listo = t
                self.get_logger().info(f'cabeceo asentado en la posición inicial a t={t:.3f} s')
            return
        if self.psi0 is None:
            return
        v = int(math.floor((psi - self.psi0) / (2 * math.pi)))
        if v <= self.vuelta_cmd:
            return
        self.vuelta_cmd = v
        obj = comun.objetivo_cabeceo(self.cfg, v)
        if obj != self.cmd_val[-1]:
            self.pub_cab.publish(Float64(data=obj))
            self.cmd_t.append(t)
            self.cmd_val.append(obj)
        j = comun.posicion_cabeceo(self.cfg, v)
        self.get_logger().info(f'cabeceo: vuelta {v} -> posición {j} '
                               f"({self.cfg['_derivado']['cabeceo_pos_deg'][j]:+.2f}°) a t={t:.3f} s")

    def cb_nube(self, i, msg):
        if self.terminado:
            return
        w, h = msg.width, msg.height
        n_h, n_v = int(self.cfg['sensor']['rayos_h']), int(self.cfg['sensor']['rayos_v'])
        w_render = (n_h - 1) * comun.factor_render_h(self.cfg) + 1 if n_h > 1 else n_h
        if h != n_v or w not in (w_render, n_h):
            # Rejilla que no corresponde a este YAML (p. ej. otro servidor de Gazebo vivo
            # publicando en los mismos tópicos): se descarta y se avisa.
            self.rejillas_ajenas += 1
            if self.rejillas_ajenas in (1, 100, 1000):
                self.get_logger().error(
                    f'Descarto nube de s{i:02d} con rejilla {w}x{h}; esperaba {w_render}x{n_v}. '
                    f'¿Hay otro servidor de Gazebo vivo? (descartadas: {self.rejillas_ajenas})')
            return
        xyz = _xyz_de_nube(msg)
        if w != n_h and n_h > 1 and (w - 1) % (n_h - 1) == 0:
            # textura_hd: el render tiene (n_h-1)·k+1 columnas; la rejilla nominal es una de cada k
            k = (w - 1) // (n_h - 1)
            xyz = xyz.reshape(h, w, 3)[:, ::k, :].reshape(-1, 3)
            w = n_h
        self.pend.append((_t(msg.header.stamp), i, xyz, w, h))

    # ------------------------------------------------------------ proceso
    def _dirs(self, w, h):
        if (w, h) not in self.dirs_cache:
            s = self.cfg['sensor']
            self.dirs_cache[(w, h)] = comun.direcciones_subrayos(w, h, float(s['fov_h_deg']), float(s['fov_v_deg']))[0]
        return self.dirs_cache[(w, h)]

    def procesar(self):
        if self.terminado or not self.pend or len(self.jt) < 2:
            return
        jt = np.asarray(self.jt)
        t_lo, t_hi = jt[0], jt[-1]
        if self.t_listo is None:                 # el servo aún va hacia la posición inicial
            n0 = len(self.pend)
            self.pend = [it for it in self.pend if it[0] > t_hi]
            self.descartadas_previas += n0 - len(self.pend)
            return
        listos, resto = [], []
        for it in self.pend:
            if it[0] < max(t_lo, self.t_inicio, self.t_listo):
                self.descartadas_previas += 1
            elif it[0] <= t_hi:
                listos.append(it)
            else:
                resto.append(it)
        self.pend = resto
        if not listos:
            return
        jpsi, jcab = np.asarray(self.jpsi), np.asarray(self.jcab)
        listos.sort(key=lambda it: it[0])
        t = np.array([it[0] for it in listos])
        sen = np.array([it[1] for it in listos])
        psi = np.interp(t, jt, jpsi)
        cab = np.interp(t, jt, jcab)
        cab_cmd = np.asarray(self.cmd_val)[np.searchsorted(np.asarray(self.cmd_t), t, side='right') - 1]
        if self.psi0 is None:
            self.psi0, self.t0 = float(psi[0]), float(t[0])
        # agrupar por tamaño de rejilla (siempre uno, pero por robustez)
        grupos = {}
        for k, it in enumerate(listos):
            grupos.setdefault((it[3], it[4]), []).append(k)
        for (w, h), ks in grupos.items():
            ks = np.array(ks)
            xyz = np.stack([listos[k][2] for k in ks])               # (B,M,3) marco del sensor
            self._procesar_lote(t[ks], sen[ks], psi[ks], cab[ks], cab_cmd[ks], xyz, w, h)

        # limpiar buffer de joint states viejos
        t_min_pend = min((it[0] for it in self.pend), default=t_hi)
        corte = np.searchsorted(jt, t_min_pend - 2.0)
        if corte > 0:
            del self.jt[:corte], self.jpsi[:corte], self.jcab[:corte]
        self._cerrar_imagenes()

    def _procesar_lote(self, t, sen, psi, cab, cab_cmd, xyz, w, h):
        B, M, _ = xyz.shape
        dist = np.linalg.norm(xyz, axis=2)
        ok = np.isfinite(dist) & (dist >= self.rmin) & (dist <= self.rmax)
        dirs = self._dirs(w, h)                                      # (M,3) nominales
        if not self.chequeo_orden and ok.any():
            # verifica que el orden de la rejilla coincide con las direcciones nominales
            u = np.where(ok[..., None], xyz / np.where(ok, dist, 1)[..., None], np.nan)
            err = np.degrees(np.nanmax(np.arccos(np.clip(np.nansum(u * dirs[None], 2), -1, 1))[ok]))
            nivel = self.get_logger().info if err < 0.05 else self.get_logger().error
            nivel(f'Rejilla {w}x{h}: desviación máx. entre rayos medidos y nominales = {err:.4f}°')
            self.chequeo_orden = True
        d_red = comun.reducir(dist, ok, self.modo)                    # (B,)
        valido = np.isfinite(d_red)
        d_ruido = d_red + self.rng.normal(0.0, self.sigma, B) if self.sigma > 0 else d_red.copy()
        p_sensor = np.zeros((B, 3))
        p_sensor[:, 0] = np.where(valido, d_ruido, 0.0)
        punto = comun.a_mundo(self.cfg, sen, psi, cab, p_sensor)
        origen = comun.origen_mundo(self.cfg, sen, psi, cab)
        fin_s = np.where(ok[..., None], xyz, dirs[None] * self.rmax)  # sin retorno -> a rango_max
        fin = comun.a_mundo(self.cfg, sen, psi, cab, fin_s)
        d_sub = np.where(ok, dist, np.inf)

        if self.fijo:
            idx_v = np.floor((t - self.t0) * self.cfg['_derivado']['rev_s_sim']).astype(int)
        else:
            idx_v = np.floor((psi - self.psi0) / (2 * math.pi)).astype(int)
        idx_v = np.maximum(idx_v, 0)
        idx_img = idx_v // self.K
        for j in np.unique(idx_img):
            m = idx_img == j
            reg = self.imagenes.setdefault(int(j), [])
            reg.append(dict(t=t[m], sensor=sen[m], psi=psi[m], cabeceo=cab[m], cabeceo_cmd=cab_cmd[m], valido=valido[m],
                            d=d_ruido[m], d_sin_ruido=d_red[m], punto=punto[m], origen=origen[m],
                            subrayos_fin=fin[m].astype(np.float32), subrayos_ok=ok[m],
                            subrayos_d=d_sub[m].astype(np.float32), vuelta=idx_v[m]))
            self.sin_ret[int(j)] = self.sin_ret.get(int(j), 0) + int((~valido[m]).sum())
        for i in np.unique(sen):
            self.ultimo_idx[i] = max(self.ultimo_idx[i], int(idx_img[sen == i].max()))

    def _cerrar_imagenes(self):
        for j in sorted(self.imagenes):
            if self.ultimo_idx.min() <= j:
                break
            self._guardar(j, self.imagenes.pop(j), self.sin_ret.pop(j, 0))
            if self.terminado:
                return

    def _guardar(self, j, regs, n_sin):
        cat = {k: np.concatenate([r[k] for r in regs]) for k in regs[0]}
        v = cat.pop('valido')
        sr = {f'sr_{k}': cat[k][~v] for k in ('t', 'sensor', 'psi', 'cabeceo', 'cabeceo_cmd', 'origen',
                                               'subrayos_fin', 'subrayos_ok')}
        datos = {k: a[v] for k, a in cat.items()}
        ruta = os.path.join(self.dir_out, f'vuelta_{j:03d}.npz')
        np.savez_compressed(ruta, **datos, **sr, n_sin_retorno=np.int64(n_sin), reduccion=self.modo,
                            sigma_m=self.sigma, giro_fijo=self.fijo, mundo=self.mundo)
        por_sensor = np.bincount(cat['sensor'], minlength=self.n)
        esperado = self.cfg['sensor']['frecuencia_hz'] / self.cfg['giro']['rev_s'] * self.K
        extra = ''
        if self.cab_activo:
            mov = np.abs(cat['cabeceo'] - cat['cabeceo_cmd']) >= comun.TOL_CABECEO_RAD
            extra = f'; {100 * mov.mean():.1f} % medidas con el servo en movimiento'
        self.get_logger().info(
            f'vuelta {j:03d}: {v.sum()} puntos, {n_sin} sin retorno; mediciones/sensor '
            f'{por_sensor.min()}..{por_sensor.max()} (esperado ≈{esperado:.1f}){extra} -> {ruta}')
        self.pub_nube.publish(self._nube(cat['punto'][v], cat['sensor'][v]))
        self.guardadas += 1
        if self.guardadas >= self.vueltas_obj:
            self.get_logger().info(f'Corrida completa: {self.guardadas} vueltas guardadas en {self.dir_out}')
            if self.salir:
                self.terminado = True

    def _nube(self, pts, sen):
        hdr = Header(frame_id='world')
        hdr.stamp = self.get_clock().now().to_msg()
        campos = [PointField(name='x', offset=0, datatype=PointField.FLOAT32, count=1),
                  PointField(name='y', offset=4, datatype=PointField.FLOAT32, count=1),
                  PointField(name='z', offset=8, datatype=PointField.FLOAT32, count=1),
                  PointField(name='sensor', offset=12, datatype=PointField.FLOAT32, count=1)]
        datos = np.column_stack([pts, sen]).astype(np.float32)
        return point_cloud2.create_cloud(hdr, campos, datos.tolist())

    def publicar_parcial(self):
        if not self.imagenes:
            return
        j = min(self.imagenes)
        regs = self.imagenes[j]
        pts = np.concatenate([r['punto'][r['valido']] for r in regs])
        sen = np.concatenate([r['sensor'][r['valido']] for r in regs])
        if len(pts):
            self.pub_parcial.publish(self._nube(pts, sen))


def main(args=None):
    rclpy.init(args=args)
    nodo = Ensamblador()
    try:
        while rclpy.ok() and not nodo.terminado:
            rclpy.spin_once(nodo, timeout_sec=0.1)
    except KeyboardInterrupt:
        pass
    finally:
        nodo.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
