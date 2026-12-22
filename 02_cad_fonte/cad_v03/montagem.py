"""Montagem do MK I v0.3: pecas, posicoes, cores e grupos moveis."""
import numpy as np
import parts as P
from params import *
from solido import *

PRETO, LARANJA, SERVO, METAL = (.085, .087, .095), (1.0, .36, .02), (.16, .16, .18), (.62, .63, .66)
VERMELHO, AMARELO, TPU = (.80, .04, .03), (.95, .70, .05), (.20, .20, .22)
POSE = dict(giro=28.0, ombro=52.0, cotovelo=-78.0, punho=-50.0)
LIM = dict(giro=(-135, 135), ombro=(-20, 110), cotovelo=(-105, 110), punho=(-110, 110))   # margem antes da colisao medida em auditoria.py


def T(x=0, y=0, z=0):
    m = np.eye(4); m[:3, 3] = (x, y, z); return m


def R(ax, a):
    c, s = np.cos(np.radians(a)), np.sin(np.radians(a))
    m = np.eye(4)
    m[:3, :3] = {"x": [[1, 0, 0], [0, c, -s], [0, s, c]], "y": [[c, 0, s], [0, 1, 0], [-s, 0, c]], "z": [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[ax]
    return m


MY = np.diag([1.0, -1, 1, 1])
ZT = 2 * ACR + SHELL_Z + LS_T
G2P = np.array([[0, 0, 1, G_EIXO], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]])     # garra -> punho


def quadros(p):
    f = {"base": np.eye(4), "torre": T(0, 0, ZT) @ R("z", p["giro"])}
    f["braco"] = f["torre"] @ T(SHOULDER_X, 0, SHOULDER_Z) @ R("y", -p["ombro"])
    f["ante"] = f["braco"] @ T(L1) @ R("y", -p["cotovelo"])
    f["mao"] = f["ante"] @ T(L2) @ R("y", -p["punho"])
    return f


def itens(hardware=True):
    """(nome, solido ja posicionado no quadro do grupo, grupo, cor, impresso?)"""
    o = []

    def add(n, s, g, cor, m=None, imp=True):
        o.append((n, s if m is None else em(s, m), g, cor, imp))

    def anel(g, y, base=np.eye(4)):
        a = P.anel_junta()
        add("anel_junta", a, g, LARANJA, base @ T(0, y, 0))
        add("anel_junta", a, g, LARANJA, base @ T(0, -y, 0) @ MY)

    def servos(g, m, lado, hl=True):
        k = P.servo(lado, horn_l=hl)
        for n, s, c in zip(("sts3215", "horn", "plugue"), k, (SERVO, METAL, (.85, .85, .82))):
            add(n, s, g, c, m, False)
    # base
    add("base_plate", P.base_plate(), "base", PRETO)
    add("base_shell", P.base_shell(), "base", PRETO, T(0, 0, ACR))
    add("faixa_frente", P.faixa_frente(), "base", LARANJA, T(0, 0, ACR))
    add("base_lid", P.base_lid(), "base", PRETO, T(0, 0, ACR + SHELL_Z))
    for x, y in P.PES:
        add("pe_tpu", P.pe_tpu(), "base", TPU, T(x, y, 0) @ R("x", 180))
    # torre
    add("turret", P.turret(), "torre", PRETO)
    for a in (0, 90, 180, 270):
        add("arco_torre", P.arco_torre(), "torre", LARANJA, R("z", a))
    for s in (1, -1):
        add("servo_cap", P.servo_cap(), "torre", PRETO, T(SHOULDER_X, s * SH_OFF, SHOULDER_Z))
    add("presilha_cabo", P.presilha_cabo(), "torre", PRETO, T(*P.TINS, P.TCL[4]))
    # elos
    for g, L, ini, nome, cob, arm, yo in (("braco", L1, P.INI1, "upper_arm", "upper_cover", "upper_armor", SH_IN + CLV_T),
                                          ("ante", L2, P.INI2, "forearm", "fore_cover", "fore_armor", CLV_IN + CLV_T)):
        add(nome, getattr(P, nome)(), g, PRETO)
        add(cob, P.belly_cover(L), g, PRETO)
        add(arm + "_L", P.armor(L, ini), g, LARANJA)
        add(arm + "_R", P.armor(L, ini), g, LARANJA, MY)
        add("upper_friso" if g == "braco" else "fore_friso", P.friso(L, ini), g, LARANJA)
        add("servo_cap", P.servo_cap(), g, PRETO, T(L))
        for x in (BR1 + 4.5, L + XB):
            add("presilha_cabo", P.presilha_cabo(), g, PRETO, T(x, 0, -PZ - 3) @ R("y", 180))
        anel(g, yo)
    # garra
    add("garra_base", P.garra_base(), "mao", PRETO, G2P)
    anel("mao", CLV_IN + CLV_T)
    add("carcaca", P.carcaca(), "mao", PRETO, G2P)
    add("disco_espiral", P.disco_espiral(), "mao", LARANJA, G2P)
    add("placa_guia", P._gstl("placa_guia"), "mao", PRETO, G2P)
    for i in (1, 2, 3):
        add("mordente_%d" % i, P._gstl("mordente_%d" % i), "mao", LARANJA, G2P)
        add("ponta_TPU_%d" % i, P._gstl("ponta_TPU_%d" % i), "mao", TPU, G2P)
    m = G2P @ T(46.2, -3, -20) @ np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, 0], [0, 0, 0, 1.0]])
    add("presilha_cabo", P.presilha_cabo(), "mao", PRETO, m)
    if hardware:
        # servo de giro: junta em Z, motor para cima. servo(): motor em -Y -> +Z
        v = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.0]])
        servos("base", T(0, 0, ACR + P.GIRO_Z) @ v, -1, False)
        servos("torre", T(SHOULDER_X, SH_OFF, SHOULDER_Z), 1, False)
        servos("torre", T(SHOULDER_X, -SH_OFF, SHOULDER_Z), -1, False)
        servos("braco", T(L1), -1)
        servos("ante", T(L2), -1)
        gs = np.array([[-1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, G_SVZ], [0, 0, 0, 1.0]])   # corpo para +X, motor para +Z
        gs[1, 2] = -1   # mantem rotacao propria
        gs[:3, 0], gs[:3, 1], gs[:3, 2] = (-1, 0, 0), (0, 0, -1), (0, -1, 0)
        servos("mao", G2P @ gs, -1, False)
        k = LS_SIZE / 2
        ls = pz(chanfro(-k, k, -k, k, 6), 0, LS_T) - cz(LS_HOLE / 2, -1, LS_T + 1)
        add("lazy_susan", ls, "base", METAL, T(0, 0, 2 * ACR + SHELL_Z), False)
        e = T(*ESTOP_XY, 2 * ACR + SHELL_Z)
        add("estop_base", cz(20, 0, 4), "base", AMARELO, e, False)
        add("estop_colar", cz(14, 4, 18), "base", (.2, .2, .2), e, False)
        add("estop_cabeca", hull(cz(20, 18, 23), cz(17, 18, 26)), "base", VERMELHO, e, False)
    return o
