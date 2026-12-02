#!/usr/bin/env python3
# Diagnósticos fuera de línea citados en resultados/RESUMEN.md (no cambian métricas oficiales).
# Uso (en WSL, con el workspace sourceado):  python3 scripts/diagnostico.py esferas | voxel
"""Diagnósticos fuera de línea sobre los datos de Gazebo (no cambian ninguna métrica oficial)."""
import copy
import os
import sys

import numpy as np

from bat_slam_gz import comun, evaluar as E

PKG = os.path.expanduser('~/Bat_SLAM/ws_batslam/src/bat_slam_gz')
R = PKG + '/resultados/'
que = sys.argv[1]

if que == 'esferas':
    for carpeta, c in (('tfmini_s_salon_objetos', 'tfmini_s'), ('tf_nova_salon_objetos_media_ponderada', 'tf_nova')):
        cfg = comun.cargar_config(f'{PKG}/config/arreglo_{c}.yaml', avisar=lambda m: None)
        prims, _ = E.cargar_mundo(f'{PKG}/worlds/salon_objetos.sdf')
        D = E.cargar_datos(R + carpeta)
        fin, ok = D['subrayos_fin'].astype(float), D['subrayos_ok']
        print(f'== {carpeta}')
        for pr in [p for p in prims if p['modelo'].startswith('objetivo')]:
            sd = E.sdf_primitiva(pr, fin.reshape(-1, 3)).reshape(ok.shape)
            golpe = ok & (np.abs(sd) < 0.02)
            med = golpe.any(axis=1)
            frac = golpe[med].sum(axis=1) / ok.shape[1] if med.any() else np.array([0.0])
            # ¿dónde quedó el punto reducido de esas mediciones? distancia a la esfera
            dp = np.abs(E.sdf_primitiva(pr, D['punto'][med])) if med.any() else np.array([np.nan])
            print(f"  {pr['modelo']}: sub-rayos que tocan la esfera = {golpe.sum()}, mediciones = {med.sum()}, "
                  f"fracción del haz sobre la esfera: media {frac.mean():.2f} máx {frac.max():.2f}; "
                  f"punto reducido a la esfera: mediana {np.nanmedian(dp):.3f} m, mín {np.nanmin(dp):.3f} m")
        for red in comun.REDUCCIONES:
            D2 = E.rehacer_reduccion(cfg, D, red, 0)
            _, st, det = E.error_mapa(prims, D2['punto'], 0.10)
            obj = {k: v['puntos_a_10cm'] for k, v in det.items() if k.startswith('objetivo')}
            print(f"  reducción {red:16s}: esferas {sum(v >= 3 for v in obj.values())}/4 {obj}; "
                  f"error medio {st['media_m']:.4f} m, % ≤10 cm {st['pct_dentro_umbral']:.1f}")

if que == 'voxel':
    for carpeta, c in (('tfmini_s_sala_vacia', 'tfmini_s'), ('tf_nova_sala_vacia', 'tf_nova')):
        cfg = comun.cargar_config(f'{PKG}/config/arreglo_{c}.yaml', avisar=lambda m: None)
        D = E.cargar_datos(R + carpeta, vueltas=[0])
        O = np.repeat(D['origen'], D['subrayos_fin'].shape[1], axis=0)
        FIN = D['subrayos_fin'].reshape(-1, 3).astype(float)
        OK = D['subrayos_ok'].ravel()
        for v in (0.05, 0.025):
            c2 = copy.deepcopy(cfg)
            c2['evaluacion']['voxel_m'] = v
            cob = E.cobertura(c2, O, FIN, OK, (2.0, 0.5))
            print(f"{carpeta} (1 vuelta) voxel {v * 100:.1f} cm: cobertura {cob['cobertura_volumetrica']:.4f}, "
                  f"zona cercana {cob['cobertura_zona_cercana']:.4f}   [Python: {cfg['esperado']['cobertura_volumetrica']}, "
                  f"{cfg['esperado']['cobertura_zona_cercana']}]", flush=True)
