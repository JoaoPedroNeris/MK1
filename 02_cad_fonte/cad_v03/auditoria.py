"""Auditoria geometrica do MK I v0.3. Uso: python auditoria.py [saida.json]
1 malhas  2 interferencias paradas  3 faixa livre das juntas  4 parafusos (rosca, cabeca, chave)
5 paredes em volta dos furos e espessura geral  6 montagem (o servo entra?)  7 eletronica"""
import sys, json
import numpy as np
import montagem as A
import parts as P
from solido import *
from params import *

R = {}
vol = lambda a, b: (a ^ b).volume()
IT = A.itens()


def malhas():
    out = {}
    for n, s in P_IMP().items():
        t = tm(s); d = (t.bounds[1] - t.bounds[0]).round(1).tolist()
        out[n] = dict(estanque=bool(t.is_watertight), corpos=len(s.decompose()), medidas=d, cm3=round(t.volume / 1000, 1),
                      cabe_220=bool(sorted(d)[-1] <= 220 and sorted(d)[-2] <= 220))
    return out


def P_IMP():
    d = {n: getattr(P, n)() for n in ("base_shell faixa_frente pe_tpu turret arco_torre servo_cap upper_arm forearm anel_junta "
                                      "presilha_cabo garra_base carcaca disco_espiral teste_garfo teste_bolso").split()}
    for n, L, i in (("upper", L1, P.INI1), ("fore", L2, P.INI2)):
        d[n + "_cover"] = P.belly_cover(L); d[n + "_friso"] = P.friso(L, i); d[n + "_armor"] = P.armor(L, i)
    return d


def paradas():
    """Todos os pares dentro de cada grupo + servo x elo movido na pose zero."""
    f = A.quadros(dict(giro=0, ombro=30, cotovelo=-20, punho=-10))
    w = [(n, em(s, f[g]), g) for n, s, g, c, i in IT]
    bb = [np.array(s.bounding_box()) for _, s, _ in w]
    out = []
    for i in range(len(w)):
        for j in range(i + 1, len(w)):
            if (bb[i][:3] > bb[j][3:]).any() or (bb[j][:3] > bb[i][3:]).any():
                continue
            if {w[i][0], w[j][0]} <= {'sts3215', 'horn', 'plugue'}:
                continue        # partes do proprio servo
            v = vol(w[i][1], w[j][1])
            if v > .5:
                out.append((w[i][0], w[i][2], w[j][0], w[j][2], round(v, 1)))
    return out


def grupo(g, extra=True):
    return uniao([s for n, s, k, c, i in IT if k == g and (extra or n != "plugue")])


def faixas(passo=2.5):
    out = {}
    base, torre, braco, ante, mao = (grupo(g) for g in ("base", "torre", "braco", "ante", "mao"))
    casos = dict(ombro=(torre, braco, A.T(SHOULDER_X, 0, SHOULDER_Z)), cotovelo=(braco, ante, A.T(L1)), punho=(ante, mao, A.T(L2)))
    for n, (fx, mv, m) in casos.items():
        r = {}
        for sg in (1, -1):
            ult = 0.0
            for a in np.arange(0, 181, passo):
                v = vol(fx, em(mv, m @ A.R("y", -sg * a)))
                if v > 1.0:
                    r["bate_" + "+-"[sg < 0]] = (sg * a, round(v, 1)); break
                ult = sg * a
            r["+-"[sg < 0]] = ult
        out[n] = r
    # ombro contra a base fixa, em varios giros
    v = 0
    out["torre_x_base"] = round(max(vol(base, em(torre, A.T(0, 0, A.ZT) @ A.R("z", a))) for a in range(-135, 136, 15)), 2)
    return out


def dentro_dos_limites():
    """Grade de poses dentro dos limites de cada junta: o que ainda bate e precisa do software?"""
    g = {k: grupo(k) for k in ("base", "torre", "braco", "ante", "mao")}
    casco = {k: tm(s.hull()).vertices for k, s in g.items()}
    bb = lambda s: np.array(s.bounding_box())
    bbase = bb(g["base"])
    def bate(s, t, bt=None):
        x, y = bb(s), bb(t) if bt is None else bt
        return (x[:3] < y[3:]).all() and (y[:3] < x[3:]).all() and vol(s, t) > 1
    mb = {}
    k = dict(garra_x_braco=0, torre=0, base=0, mesa=0)
    n = livres = 0
    for o in range(-20, 111, 10):
        for c in list(range(-105, 111, 15)):
            for p in range(-110, 111, 44):
                f = A.quadros(dict(giro=0, ombro=o, cotovelo=c, punho=p))
                if (c, p) not in mb:
                    mb[c, p] = bate(em(g["mao"], np.linalg.inv(f["braco"]) @ f["mao"]), g["braco"])
                w = {q: em(g[q], f[q]) for q in ("braco", "ante", "mao", "torre")}
                r = dict(garra_x_braco=mb[c, p], torre=any(bate(w[q], w["torre"]) for q in ("ante", "mao")),
                         mesa=min((casco[q] @ f[q][2, :3] + f[q][2, 3]).min() for q in ("braco", "ante", "mao")) < -PE_H,
                         base=any(bate(w[q].rotate((0, 0, gi)), g["base"], bbase) for q in ("braco", "ante", "mao") for gi in (0, 40, 90, 135)))
                n += 1; livres += not any(r.values())
                for q, v in r.items(): k[q] += bool(v)
    return dict(poses=n, livres=livres, por_tipo=k)


# ------------------------------------------------------------------ parafusos
def parafusos():
    """cada um: grupo de pecas (no referencial local), boca da cabeca, direcao, comprimento, rosca esperada"""
    L = []
    def p(nome, solidos, cab, d, comp, alvo, qtd, chave=60.0):
        L.append(dict(nome=nome, s=solidos, cab=np.array(cab, float), d=np.array(d, float), comp=comp, alvo=alvo, qtd=qtd, chave=chave))
    cap, bol = P.servo_cap(), P.bolso()
    p("tampa do servo, tras", [cap, bol], (XB, 12, PKZ + WALL), (0, 0, -1), 8, "inserto", 8)
    p("tampa do servo, frente", [cap, bol], (XF, 0, PKZ + WALL), (0, 0, -1), 8, "inserto", 4)
    pres = P.presilha_cabo()
    for nm, L_, elo in (("braco", L1, P.upper_arm()), ("antebraco", L2, P.forearm())):
        cob = P.belly_cover(L_)
        for x in (BR1 + 4.5, L_ + XB):
            m = A.T(x, 0, -PZ - 3) @ A.R("y", 180)
            p("tampa de baixo + presilha (%s, x=%.0f)" % (nm, x), [elo, cob, em(pres, m)], (x, 0, -PZ - 3 - 6.2), (0, 0, 1), 14, "inserto", 1)
    t = P.turret()
    p("presilha da torre", [t, em(pres, A.T(*P.TINS, P.TCL[4]))], (*P.TINS, P.TCL[4] + 6.2), (0, 0, -1), 12, "inserto", 1)
    sv = P.servo(-1)
    for nm, g, fs in (("cotovelo/punho", P.forearm(), {1: HL, -1: HM}), ("garfo da garra", None, None)):
        if g is None: continue
        for s in (1, -1):
            x, z = P.pol(7, 45)
            p("garfo no horn %s (%s)" % ("livre" if s > 0 else "do motor", nm), [g], (x, s * (fs[s] + GAP + PISO), z), (0, -s, 0), 8, "horn", 8)
    x, z = P.pol(7, 45)
    p("garfo no horn do motor (ombro)", [P.upper_arm()], (x, SH_OFF + HM + GAP + PISO, z), (0, -1, 0), 8, "horn", 8)
    x, y = P.pol(7, 45)
    p("torre no horn do giro (por cima)", [t], (x, y, -HUB_H + PISO), (0, 0, -1), 8, "horn", 4, 90.0)
    d, car, gb, pl = P.disco_espiral(), P.carcaca(), P.garra_base(), P._gstl("placa_guia")
    x, y = P.pol(7, 35)
    p("disco espiral no horn", [d], (x, y, 5.5), (0, 0, -1), 6, "horn", 4)
    for i, (x, y) in enumerate(P.FL):
        p("flange da garra %d" % (i + 1), [car, gb], (x, y, 3.2), (0, 0, -1), 8, "inserto", 1)
    x, y = P.pol(37.5, 30)
    p("placa-guia na carcaca", [pl, car], (x, y, 15), (0, 0, -1), 12, "inserto", 3)
    m = A.T(46.2, -3, -20) @ np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, 0], [0, 0, 0, 1.0]])
    p("presilha do punho", [gb, em(pres, m)], (46.2 + 6.2, -3, -20), (-1, 0, 0), 12, "inserto", 1)
    sh, lid, pla = P.base_shell(), em(P.base_lid(), A.T(0, 0, SHELL_Z)), em(P.base_plate(), A.T(0, 0, -ACR))
    for i, (x, y) in enumerate(COLUNAS):
        p("tampa da base %d" % (i + 1), [sh, lid], (x, y, SHELL_Z + ACR), (0, 0, -1), 12, "inserto", 1)
        p("placa da base %d" % (i + 1), [sh, pla], (x, y, -ACR), (0, 0, 1), 12, "inserto", 1)
    out = []
    for q in L:
        d_ = q["d"]
        z = np.array([0, 0, 1.0])
        # base ortonormal com eixo -> direcao de aperto
        a = np.array([1.0, 0, 0]) if abs(d_[0]) < .9 else np.array([0, 1.0, 0])
        u = np.cross(a, d_); u /= np.linalg.norm(u); v = np.cross(d_, u)
        M_ = np.eye(4); M_[:3, 0], M_[:3, 1], M_[:3, 2], M_[:3, 3] = u, v, d_, q["cab"]
        haste = em(cz(1.5, 0.01, q["comp"]), M_)
        cabeca = em(cz(2.75, -3.0, -0.01), M_)
        chave = em(cz(1.45, -q["chave"], -3.0), M_)
        s = uniao(q["s"])
        an = em(cz(2.7, .05, .15) - cz(1.8, 0, .2), M_)
        apoio = vol(s, an) / an.volume()
        # comprimento dentro de inserto (furo d4,2): amostra a parede em r=1,9 (passante d3,4 = solido; inserto = vazio)
        hs = np.arange(.05, q["comp"], .1)
        r = 1.9
        cheio = np.array([vol(s, em(cz(2.0, h - .04, h + .04) - cz(1.8, h - .05, h + .05), M_)) > .01 for h in hs])
        pega = None
        if q["alvo"] == "inserto":
            prof = np.where(cheio)[0]
            pega = round(q["comp"] - (hs[prof[-1]] + .05 if len(prof) else 0), 1)
        else:
            prof = np.where(cheio)[0]
            pega = round(q["comp"] - (hs[prof[-1]] + .05), 1) - GAP
        out.append(dict(nome=q["nome"], qtd=q["qtd"], M3=q["comp"], rosca_mm=round(float(pega), 2), apoio_cabeca=round(apoio, 2), haste_bate=round(vol(s, haste), 2),
                        cabeca_bate=round(vol(s, cabeca), 2), chave_bate=round(vol(s, chave), 2), alvo=q["alvo"]))
    return out


def paredes_furos():
    """Parede radial minima em volta de cada inserto (raios a partir do eixo) e fundo."""
    H = []
    f = lambda peca, nome, o, d, prof: H.append((peca, nome, np.array(o, float), np.array(d, float), prof))
    S = P_IMP()
    for n, x0, y0, z0 in (("upper_arm", L1, 0, 0), ("forearm", L2, 0, 0), ("turret", SHOULDER_X, SH_OFF, SHOULDER_Z), ("turret", SHOULDER_X, -SH_OFF, SHOULDER_Z)):
        for x, y in ((XF, 0), (XB, 12), (XB, -12)):
            f(n, "tampa do servo (%.0f,%.0f)" % (x, y), (x0 + x, y0 + y, z0 + PKZ), (0, 0, -1), 9)
    for n, L in (("upper_arm", L1), ("forearm", L2)):
        for x in (BR1 + 4.5, L + XB): f(n, "tampa de baixo", (x, 0, -PZ), (0, 0, 1), INSERT_H)
    f("turret", "presilha", (*P.TINS, P.TCL[4]), (0, 0, -1), INSERT_H)
    for x, y in P.FL: f("garra_base", "flange (%.0f,%.0f)" % (x, y), (x, y, 0), (0, 0, -1), INSERT_H)
    f("garra_base", "presilha", (46.2, -3, -20), (-1, 0, 0), INSERT_H)
    for a in (30, 150, 270): f("carcaca", "orelha", (*P.pol(37.5, a), 9), (0, 0, -1), INSERT_H)
    for x, y in COLUNAS:
        f("base_shell", "coluna topo", (x, y, SHELL_Z), (0, 0, -1), 9); f("base_shell", "coluna fundo", (x, y, 0), (0, 0, 1), 9)
    out = []
    for peca, nome, o, d, prof in H:
        t = tm(S[peca])
        a = np.array([1.0, 0, 0]) if abs(d[0]) < .9 else np.array([0, 1.0, 0])
        u = np.cross(a, d); u /= np.linalg.norm(u); v = np.cross(d, u)
        orig, dirs = [], []
        for h in np.arange(.6, prof - .3, .6):
            for g in np.radians(np.arange(0, 360, 7.5)):
                k = np.cos(g) * u + np.sin(g) * v
                orig.append(o + d * h + k * (INSERT_M3 / 2 + .02)); dirs.append(k)
        orig, dirs = np.array(orig), np.array(dirs)
        loc, ir, _ = t.ray.intersects_location(orig, dirs, multiple_hits=False)
        w = np.full(len(orig), 99.0); w[ir] = np.linalg.norm(loc - orig[ir], axis=1)
        loc, ir, _ = t.ray.intersects_location([o + d * (prof + .05)], [d], multiple_hits=False)
        out.append(dict(peca=peca, furo=nome, parede=round(float(w.min()), 2), fundo=round(float(np.linalg.norm(loc[0] - o) - prof), 1) if len(loc) else 0))
    return out


def espessura():
    """Espessura local: raio para dentro a partir de 6000 pontos da superficie de cada peca."""
    import trimesh
    out = {}
    for n, s in P_IMP().items():
        t = tm(s)
        p, fi = trimesh.sample.sample_surface(t, 6000, seed=1)
        nn = t.face_normals[fi]
        loc, ir, itri = t.ray.intersects_location(p - nn * .01, -nn, multiple_hits=False)
        w = np.linalg.norm(loc - p[ir], axis=1)
        par = (t.face_normals[itri] * nn[ir]).sum(1) < -.9       # so paredes de faces quase paralelas
        w, q = w[par], p[ir][par]
        k = np.argsort(w)[:max(3, int(.002 * len(w)))]
        out[n] = dict(p01=round(float(np.percentile(w, 1)), 2), min=round(float(w.min()), 2), onde=q[k[0]].round(1).tolist(),
                      frac_menor_3_2=round(float((w < 3.15).mean()), 3), frac_menor_1_2=round(float((w < 1.15).mean()), 4))
    return out


def montagem_servo():
    """O servo entra no bolso (de cima) com o plugue ligado? E o da base e o da garra?"""
    out = {}
    corpo = P.servo(-1, horn_l=True)
    sv = uniao(corpo)
    for n, elo in (("teste_bolso", P.teste_bolso()),):
        out[n] = round(max(vol(elo, sv.translate((0, 0, h))) for h in np.arange(0, 40, 2)), 2)
    t = P.turret()
    for s in (1, -1):
        k = uniao(P.servo(s, horn_l=False)).translate((SHOULDER_X, s * SH_OFF, SHOULDER_Z))
        out["ombro %+d" % s] = round(max(vol(t, k.translate((0, 0, h))) for h in np.arange(0, 40, 2)), 2)
    # os dois plugues do ombro nao se encontram
    a = P.servo(1, horn_l=False)[2].translate((0, SH_OFF, 0)); b = P.servo(-1, horn_l=False)[2].translate((0, -SH_OFF, 0))
    out["plugues do ombro entre si"] = round(vol(a, b), 2)
    g = [s for n, s, k, c, i in IT if k == "base" and n in ("sts3215", "horn", "plugue")]
    sh = P.base_shell().translate((0, 0, ACR))
    out["giro na carcaca"] = round(max(vol(sh, uniao(g).translate((0, 0, h))) for h in np.arange(0, 45, 2)), 2)
    m = [s for n, s, k, c, i in IT if k == "mao" and n in ("sts3215", "horn", "plugue")]
    gb = [s for n, s, k, c, i in IT if k == "mao" and n == "garra_base"][0]
    out["garra"] = round(max(vol(gb, uniao(m).translate((h, 0, 0))) for h in np.arange(0, 45, 2)), 2)
    return out


def eletronica():
    F, Z = WALL, SHELL_Z
    bz = WALL + 6; ux, uy = UNO_O; ucy = uy + 37.785; ucz = bz + 1.6 + 5.45
    e = ESTOP_XY
    B = {"arduino_uno": (ux, ux + 68.6, uy, uy + 53.4, bz, bz + 23.6), "usb_do_uno": (ux - 6.35, ux, ucy - 6, ucy + 6, bz + 1.6, bz + 12.5),
         "plugue_usb": (ux - 36.35, ux - 6.35, ucy - 8, ucy + 8, ucz - 5.75, ucz + 5.75), "waveshare": (26, 68, 30, 63, F, F + 18.5),
         "rele": (-62, -12, -72, -46, F, F + 19), "fusivel": (-62, -12, -66, -54, 30, 44), "wago": (-62, -24.8, -36, -22.9, F, F + 8.2),
         "jack": (-86.5, -64.5, -48, -32, 18, 34), "estop": (e[0] - 16.5, e[0] + 16.5, e[1] - 16.5, e[1] + 16.5, Z - 48, Z)}
    sh = P.base_shell()
    S = {k: bx(*[v + (.05 if i % 2 == 0 else -.05) for i, v in enumerate(b)]) for k, b in B.items()}
    g = uniao([s for n, s, k, c, i in IT if k == "base" and n in ("sts3215", "plugue", "horn")]).translate((0, 0, -ACR))
    out = {"x carcaca": {k: round(vol(sh, s), 1) for k, s in S.items()}, "x servo de giro": {k: round(vol(g, s), 1) for k, s in S.items() if vol(g, s) > .1}}
    ks = list(S); out["entre si"] = [(a, b, round(vol(S[a], S[b]), 1)) for i, a in enumerate(ks) for b in ks[i + 1:] if vol(S[a], S[b]) > .1]
    hub = em(P.turret(), A.T(0, 0, SHELL_Z + ACR + LS_T))
    out["x torre"] = {k: round(vol(hub, s), 1) for k, s in S.items() if vol(hub, s) > .1}
    es = uniao([s for n, s, k, c, i in IT if n.startswith("estop")]).translate((0, 0, -ACR))
    out["botao x torre: folga"] = round(hub.min_gap(es, 50), 1)
    out["lid x cubo: folga"] = round(31 - HUB_R, 1)
    return out


if __name__ == "__main__":
    so = sys.argv[2].split(",") if len(sys.argv) > 2 else ["malhas", "paradas", "faixas", "parafusos", "paredes_furos", "espessura", "montagem_servo", "eletronica", "dentro_dos_limites"]
    for f in so:
        r = R[f] = globals()[f]()
        print("==", f)
        if isinstance(r, dict):
            for k, v in r.items(): print("  ", k, v)
        else:
            for v in r: print("  ", v)
    if len(sys.argv) > 1 and sys.argv[1] != "-":
        json.dump(R, open(sys.argv[1], "w"), indent=1, ensure_ascii=False, default=float)
