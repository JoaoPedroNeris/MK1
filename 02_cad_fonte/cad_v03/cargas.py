"""Massas, torques e carga util do MK I v0.3. Uso: python cargas.py [saida.json]"""
import os
import sys, json
import numpy as np
import montagem as A
from solido import tm
from params import *

RHO = {"PLA": 1.24, "PETG": 1.27}
NOM, PICO = 10.0, 30.0            # kg.cm, ficha C018
XP = G_EIXO + 50.7                # centro do objeto entre as pontas, a partir do eixo do punho


GRAMAS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "gramas_3p15.json")))


def massa(n, s, mat="PLA"):
    """Gramas do PrusaSlicer (PLA, 3 perimetros, 15% giroide, sem suporte). O que nao esta na lista e
    estimado por casca de 1,1 mm + 15%. Mudou uma peca? Fatie de novo e atualize gramas_3p15.json."""
    t = tm(s)
    if n in GRAMAS: return GRAMAS[n], t.center_mass
    casca = min(t.volume, t.area * 1.1)
    return RHO[mat] * (casca + .15 * (t.volume - casca)) / 1000, t.center_mass


def grupos():
    G = {}
    for n, s, g, c, imp in A.itens():
        if n == "plugue": continue
        if imp:
            if n in ("base_plate", "base_lid"): m, cg = tm(s).volume * 1.19 / 1000, tm(s).center_mass
            else: m, cg = massa(n, s)
        elif n == "sts3215": m, cg = SV_MASS, tm(s).center_mass
        elif n == "horn": m, cg = 6.0, tm(s).center_mass
        else: continue
        G.setdefault(g, []).append((n, m, cg))
    out = {}
    for g, l in G.items():
        extra = dict(braco=14, ante=14, mao=14).get(g, 0)       # parafusos, insertos, cabo (estimado)
        M = sum(m for _, m, _ in l); cg = sum(m * c for _, m, c in l) / M
        out[g] = (M + extra, cg)
    return out, G


def torques(g, o, c, p, carga=0.0):
    a1, a2, a3 = np.radians(o), np.radians(o + c), np.radians(o + c + p)
    X = lambda r, a: r[0] * np.cos(a) - r[2] * np.sin(a)
    el, wr = L1 * np.cos(a1), L1 * np.cos(a1) + L2 * np.cos(a2)
    P = [("b", g["braco"][0], X(g["braco"][1], a1)), ("a", g["ante"][0], el + X(g["ante"][1], a2)),
         ("m", g["mao"][0], wr + X(g["mao"][1], a3)), ("c", carga, wr + XP * np.cos(a3))]
    t = [sum(m * x for _, m, x in P), sum(m * (x - el) for k, m, x in P if k != "b"), sum(m * (x - wr) for k, m, x in P if k in "mc")]
    return np.array(t) / 1e4          # g.mm -> kg.cm


def ik(R, z=20.0):
    """Garra vertical para baixo sobre um ponto a R mm do eixo da base, z acima da mesa."""
    H = A.ZT + SHOULDER_Z + PE_H
    wx, wz = R - SHOULDER_X, z + XP - H
    d = np.hypot(wx, wz)
    if d > L1 + L2 - 1: return None
    t2 = -np.arccos((d * d - L1 ** 2 - L2 ** 2) / (2 * L1 * L2))
    t1 = np.arctan2(wz, wx) - np.arctan2(L2 * np.sin(t2), L1 + L2 * np.cos(t2))
    q = np.degrees([t1, t2]); return q[0], q[1], -90 - q[0] - q[1]


if __name__ == "__main__":
    g, G = grupos()
    out = dict(massa_g={k: round(v[0]) for k, v in g.items()}, pecas={k: [(n, round(m, 1)) for n, m, _ in l] for k, l in G.items()})
    out["alcance_ate_o_objeto_mm"] = round(L1 + L2 + XP)
    for w in (0, 100, 150, 200): out["esticado_%dg" % w] = torques(g, 0, 0, 0, w).round(1).tolist()
    out["mesa"] = []
    for R in range(140, 421, 20):
        q = ik(R)
        if q is None: continue
        ok = all(A.LIM[k][0] <= v <= A.LIM[k][1] for k, v in zip(("ombro", "cotovelo", "punho"), q))
        t0, t1 = abs(torques(g, *q)), abs(torques(g, *q, 200))
        out["mesa"].append(dict(R=R, juntas=[round(v) for v in q], dentro_dos_limites=ok, vazio=t0.round(1).tolist(), com_200g=t1.round(1).tolist()))
    # pior caso na grade, com o ombro dividido 50/50 e 70/30
    for w in (0, 100, 150, 200):
        T = np.array([abs(torques(g, o, c, p, w)) for o in range(-20, 111, 10) for c in range(-100, 111, 10) for p in range(-110, 111, 20)]).max(0)
        out["pior_%dg" % w] = dict(ombro_total=round(T[0], 1), por_servo_50_50=round(T[0] / 2, 1), por_servo_70_30=round(.7 * T[0], 1), cotovelo=round(T[1], 1), punho=round(T[2], 1))
    for k, v in out.items(): print(k, v)
    if len(sys.argv) > 1: json.dump(out, open(sys.argv[1], "w"), indent=1, ensure_ascii=False, default=float)
