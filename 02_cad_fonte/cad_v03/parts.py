"""
Pecas do MK I v0.3. Cada funcao devolve um solido no referencial da propria peca.

Junta: eixo em Y na origem, elo para +X. Servo do cotovelo e do punho: horn do MOTOR em -Y,
horn livre e conectores em +Y. Ombro: motores para fora, conectores para o canal central.
"""
import os
from functools import lru_cache
import numpy as np
from solido import *
from params import *

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
A45 = (45, 135, 225, 315)


def pol(r, a, x=0.0, y=0.0):
    return x + r * np.cos(np.radians(a)), y + r * np.sin(np.radians(a))


def _janela(regiao, tira, folga, raio=1.6):
    """Alivio 2D: 'regiao' menos 'tira' engordada de 'folga', com cantos arredondados."""
    J = mf.JoinType.Round
    k = regiao - tira.offset(folga, J, 2.0, 48)
    return k.offset(-raio, J, 2.0, 48).offset(raio, J, 2.0, 48)


def _circ(raio, x=0, y=0):
    return mf.CrossSection.circle(raio, 96).translate((x, y))


def _tri(x0, x1, z0, z1, n, nerva=3.4):
    """n triangulos alternados (trelica) entre x0 e x1; as nervuras em diagonal tem 'nerva' mm na perpendicular."""
    h = z1 - z0
    k = nerva * .6                               # recuo horizontal de cada lado: resolve p e k juntos
    for _ in range(30):
        p = (x1 - x0 + 2 * k) / (n + 1)          # meio passo da trelica
        k = nerva * np.hypot(p, h) / h / 2
    f = (p - k - .6) / p                         # altura em que a ponta fica com 1,2 mm
    out = []
    for i in range(n):
        a = x0 - k + i * p
        m = a + p
        z, t = (z0, z1) if i % 2 == 0 else (z1, z0)
        out.append([(a + k, z), (a + 2 * p - k, z), (m + .6, z + (t - z) * f), (m - .6, z + (t - z) * f)])
    return out


# ============================================================ servo (referencia, nao imprime)
def servo(lado_motor=-1, horn_m=True, horn_l=True, plugue=True):
    s = -lado_motor     # +1: conectores em +Y
    x0, w = -(SV_L - SV_EIXO), SV_W / 2
    a = [bx(x0, SV_DEGRAU, -16, 16, -w, w, .8), bx(SV_DEGRAU - 2, SV_EIXO, -14.5, 14.5, -w, w, .8),
         bx(x0 + 2, SV_DEGRAU - 3.5, -SV_RES_M, 0, -7.5, 7.5), bx(-29.8, -17.7, 0, SV_RES_L, -10, 10),
         cy(3, 14, PINO_L), cy(2.95, -17.9, -14)]
    h = [cy(HORN_D / 2, -HM, -HM + 2.5), cy(4.5, -HM + 2, -14.5), cy(3, -HM - 1.8, -HM)] if horn_m else []
    l = [cy(HORN_D / 2, HL - 2.1, HL), cy(4.5, 14.5, HL - 2), cy(3, PINO_L, PINO_L + 2.0)] if horn_l else []
    p = [bx(*CON_X, 15, SV_H32 / 2 + PLUG, -CON_Z, CON_Z)] if plugue else []
    return [uniao(k).mirror((0, 1, 0)) if s < 0 else uniao(k) for k in (a, h + l, p) if k]


# ============================================================ bolso e tampa do servo
def _frisos(z0, z1, e=.5):
    """e > 0: funde nas paredes de ponta (bolso); e < 0: folga (tampa)."""
    out = []
    for s in (1, -1):
        for x0, x1, y in ((PKX0 - e, -9.0, RID_Y32), (-3.0, PKX1 + e, RID_Y29)):
            out.append(bx(x0, x1, min(s * y, s * PKY), max(s * y, s * PKY), z0, z1))
    return out


def _ponta():
    return uniao(cy(FRONT_R, -80, 80), bx(-200, 0, -80, 80, -80, 80))


def bolso(leve=False):
    """leve: piso vazado e paredes de ponta afinadas longe dos insertos. O encaixe do servo e o mesmo."""
    b = bx(PX0, PX1, -PKY, PKY, -PZ, PKZ, 1.0) ^ _ponta()
    b = b - bx(PKX0, PKX1, -PKY - 1, PKY + 1, -PKZ, PKZ + 1)
    if leve:
        zi = PKZ - 9 - WALL                                                   # 3,2 mm abaixo do inserto
        x = PKX1 + WALL
        b = b - hull(bx(x, x + 30, -30, 30, -PZ - 1, zi - 7.2), bx(x + 7.2, x + 30, -30, 30, -PZ - 1, zi))   # queixo a 45 graus
        for q in (1, -1):                                                      # frente: nervura central com o inserto
            b = b - bx(x, x + 30, min(q * 5.4, q * 30), max(q * 5.4, q * 30), -PZ - 1, PKZ + 1)
        b = b - bx(PX0 - 1, PKX0 - WALL, -6.4, 6.4, -PZ + INSERT_H + WALL, PKZ + 1)      # miolo entre os 2 insertos de tras
        for i in range(3):                                                     # piso: 3 janelas em diagonal
            x = -29.7 + i * 11.5
            b = b - pz([(x, -11), (x + 7.8, -11), (x + 12.8, 0), (x + 7.8, 11), (x, 11), (x + 5, 0)], -PZ - 1, -PKZ + 1)
    b = uniao(b, _frisos(-PKZ - .5, -PKZ + RID_H))
    return corta(b, [cz(INSERT_M3 / 2, PKZ - 9, PKZ + 1, x, y) for x, y in ((XF, 0), (XB, 12), (XB, -12))])


def servo_cap():
    """Tampa do servo, igual nos 4 bolsos. Venezianas inclinadas: o servo respira e o topo ganha desenho."""
    b = bx(PX0, PX1, -PKY, PKY, PKZ, PZ + 6, 0) ^ _ponta()
    c = 3.6
    b = b ^ hull(bx(PX0, PX1, -PKY, PKY, PKZ - 1, PZ - c), bx(PX0 + c, PX1 - c, -PKY + c, PKY - c, PKZ - 1, PZ))
    b = uniao(b, _frisos(PKZ - RID_H, PKZ + 1.0, -.2))
    f = []
    for x, y in ((XF, 0), (XB, 12), (XB, -12)):
        f.append(cz(SCREW_M3 / 2, 0, 30, x, y))
        f.append(cz(HEAD_M3 / 2, PKZ + WALL, 30, x, y))       # sobra 3,2 mm sob a cabeca: M3x8 nos tres
    for i in range(5):
        x = -27.0 + i * 7.4
        f.append(pz([(x, -9), (x + 3.2, -9), (x + 3.2 + 7, 0), (x + 3.2, 9), (x, 9), (x + 7, 0)], 0, 30))
    return corta(b, f)


# ============================================================ garfo
def garfo(y_in, faces, leve=True):
    """faces: {+1: face do horn em +Y, -1: idem em -Y}."""
    add, cut = [], []
    yo = y_in + CLV_T
    for s in (1, -1):
        yh = faces[s] + GAP
        lo, hi = sorted((s * y_in, s * yo))
        add.append(cy(CLV_R, lo, hi))
        add.append(bx(0, BR1, lo, hi, -PZ, PZ, .8))
        lo, hi = sorted((s * yh, s * (y_in + .5)))
        add.append(cy(BOSS_R, lo, hi))
        piso = yh + PISO
        lo, hi = sorted((s * piso, s * (yo + 1)))
        cut.append(cy(4.2, lo, hi))
        for a in A45:
            x, z = pol(HORN_PCD / 2, a)
            cut.append(cy(HEAD_M3 / 2, lo, hi, x, z))
            l2, h2 = sorted((s * (yh - 1), s * (yo + 1)))
            cut.append(cy(SCREW_M3 / 2, l2, h2, x, z))
        l2, h2 = sorted((s * (yh - 1), s * (yo + 1)))
        cut.append(cy(HORN_CTR / 2, l2, h2))
        for k in range(8 if leve else 0):                                      # alivio escondido pelo anel laranja
            x, z = pol(17.0, 45 * k)
            cut.append(cy(3.5, l2, h2, x, z))
        # sulco que localiza o anel laranja
        l3, h3 = sorted((s * (yo - 1.2), s * (yo + 1)))
        cut.append(cy(19.7, l3, h3) - cy(16.3, l3 - 1, h3 + 1))
    add.append(bx(BR0, BR1, -yo, yo, -PZ, PZ, 2.0))
    return add, cut


def anel_junta():
    """Anel laranja das juntas (6x), fita VHB; o centro aberto deixa os parafusos do horn acessiveis."""
    r = uniao(cy(23.4, 0, 1.3), cy(23.4, 1.3, ANEL_T, r2=22.0), cy(19.4, -1.0, .1)) 
    r = corta(r, cy(16.6, -2, .0), cy(13.4, -2, 4), cy(13.4, 1.4, ANEL_T + .01, r2=14.6))
    f = []
    for k in range(24):
        if k % 8 in (0,):
            continue
        a = 15 * k
        f.append(bx(19.6, 26, 1.3, 4, -.7, .7).rotate((0, a, 0)))
    for a in (0, 120, 240):
        f.append(bx(12, 26, 1.3, 4, -3.0, 3.0).rotate((0, a, 0)))
    return corta(r, f)


# ============================================================ elos
def _secao(d=0.0):
    """Contorno (y, z) da viga, deslocado d para dentro."""
    k = d * (np.sqrt(2) - 1)
    y, z = PKY - d, PZ - d
    t, b = CH_TOP - d + k, CH_BOT - d + k
    return [(-y + b, -z), (y - b, -z), (y, -z + b), (y, z - t), (y - t, z), (-y + t, z), (-y, z - t), (-y, -z + b)]


def armor_span(L, ini):
    return ini, L - 37.0


def _placa_lado(x0, x1):
    """Contorno lateral (x, z) da placa laranja: paralelogramo com bico."""
    return [(x0, -10.5), (x1 - 9, -10.5), (x1, -1.5), (x1 - 12, PZ), (x0 + 12, PZ), (x0 + 0, 4)]


def _pinos(x0, x1):
    return x0 + 4.5, x1 - 9.0


def _trelica(x0, x1):
    """Janelas que atravessam a placa laranja e a parede da viga."""
    a, b = x0 + 10.5, x1 - 15.0
    return _tri(a, b, -7.0, 7.0, max(3, int(round((b - a) / 10.0)) - 1))


def _elo(L, y_in, faces, ini):
    add, cut = garfo(y_in, faces)
    xe = L + PX0 + 1.0
    add += [px(_secao(), BR1 - 2, xe), bolso(True).translate((L, 0, 0))]
    corpo = uniao(add)
    # canal de cabos: aberto por baixo, teto de 3,2 mm
    y, zt, c = PKY - WALL, PZ - WALL, CH_TOP - 1.8
    canal = px([(-y, -PZ - 1), (y, -PZ - 1), (y, zt - c), (y - c, zt), (-y + c, zt), (-y, zt - c)], BR1 - 2.5, L + PX0 - .3)
    xi = BR1 + 4.5                                                            # torre do inserto da tampa de baixo
    cut.append(canal - bx(BR1 - 4, xi + INSERT_M3 / 2 + WALL, -5.4, 5.4, -PZ - 2, -PZ + INSERT_H + WALL))
    for s in (1, -1):                                                         # parede de tras do bolso: so 3,2 mm fora dos insertos
        cut.append(bx(L + PX0 - 1, L + PKX0 - WALL, min(s * 5.4, s * y), max(s * 5.4, s * y), -PZ - 1, PKZ - 9 - WALL))
    cut.append(bx(L + PX0 - 1, L + PX0 + 1.2, -6.4, 6.4, -PZ + INSERT_H + WALL, zt - .1))   # abre a pele entre o canal e o miolo do bolso
    cut.append(bx(L + PX0 - .3, L + 60, -40, 40, PKZ, 40))                        # assento da tampa do servo
    cut.append(bx(BR0 + 3.4, BR1 - 2, -y, y, -PZ + WALL, zt - c))             # ponte oca
    cut.append(bx(BR0 - 1, BR0 + 4, -11, 11, -6, 7, 0))                              # cabo pela ponte
    cut.append(bx(L + PX0 - 1, L + PKX0 + 1, 10.5, PKY + 1, -9.5, .5))           # cabo do servo: lado +Y -> canal
    for x in (BR1 + 4.5, L + XB):
        cut.append(cz(INSERT_M3 / 2, -PZ - 1, -PZ + INSERT_H, x, 0))
    x0, x1 = armor_span(L, ini)
    for s in (1, -1):                                                             # furos cegos que localizam a placa laranja
        for x in _pinos(x0, x1):
            lo, hi = sorted((s * (PKY - 1.3), s * (PKY + 1)))
            cut.append(cy(2.7, lo, hi, x, -5.0))
        for t in _trelica(x0, x1):
            cut.append(py(t, min(s * (y - 1), s * 40), max(s * (y - 1), s * 40)))
    for t in _tri(*_topo(L, ini), -9.0, 9.0, 3 if L > L2 else 4):              # topo em trelica (era o friso laranja)
        cut.append(pz(t, PZ - 9, PZ + 1))
    return corpo, cut


def _topo(L, ini):
    return (ini + 2 if L > L2 else BR1 + 6), L + PX0 - 4


INI1, INI2 = 69.0, 42.0


def upper_arm():
    corpo, cut = _elo(L1, SH_IN, {1: SH_OFF + HM, -1: SH_OFF + HM}, INI1)
    yo = SH_IN + CLV_T
    esc = []
    for s in (1, -1):       # escoras em diagonal do garfo largo ate a viga
        a = hull(bx(30, BR1, min(s * (yo - 6), s * yo), max(s * (yo - 6), s * yo), -13, 13, 1.5),
                 bx(60, 68, min(s * 13, s * (PKY - .2)), max(s * 13, s * (PKY - .2)), -13, 9.5, 1.5))
        esc.append(a)
        cut.append(bx(BR0 - 1, BR1 + 1, min(s * 23.5, s * 38.5), max(s * 23.5, s * 38.5), -13.6, 13.6, 2.0))     # ponte vazada
    corpo = uniao(corpo, esc)
    return corta(corpo, cut)


def forearm():
    corpo, cut = _elo(L2, CLV_IN, {1: HL, -1: HM}, INI2)
    return corta(corpo, cut)


def armor(L, ini):
    """Placa laranja do lado +Y: abraca a lateral e a faceta de cima da viga. A do lado -Y e o espelho."""
    x0, x1 = armor_span(L, ini)
    casca = px(_secao(-ARM_T), x0 - 5, x1 + 5) - px(_secao(-.08), x0 - 6, x1 + 6)
    casca = casca ^ bx(x0 - 5, x1 + 5, 5, 40, -12, 40)
    fora = py(_placa_lado(x0, x1), 5, 40)
    p = casca ^ fora
    # frente: o topo da placa sobre o bolso so vai ate a tampa do servo
    p = p - bx(L + PX0 - .5, L + 40, 0, 40, PKZ - 1.0, 40)
    p = uniao(p, [cy(2.4, PKY - 1.1, PKY + .5, x, -5.0) for x in _pinos(x0, x1)])
    return corta(p, [py(t, PKY - .5, 40) for t in _trelica(x0, x1)])


def belly_cover(L):
    x0, x1 = BR1 - 1, L + XB + 5.5
    z = -PZ
    p = bx(x0, x1, -PKY + CH_BOT, PKY - CH_BOT, z - 3, z, 1.0)
    c = [cz(SCREW_M3 / 2, z - 9, z + 9, x, 0) for x in (BR1 + 4.5, L + XB)]
    xa, xb = BR1 + 4.5 + CLIP_C / 2 + .5, L + XB - CLIP_C / 2 - .5
    for a, b in ((xa, xa + NOTCH_L), (xb - NOTCH_L, xb)):
        c.append(bx(a, b, CABO_Y0 - .5, PKY + 1, z - 9, z + 9))
    n0, n1 = xa + NOTCH_L + 4, xb - NOTCH_L - 4
    n = int((n1 - n0 - 6) // 8.6)
    for i in range(n):
        x = n0 + (n1 - n0 - 8 - 8.6 * (n - 1)) / 2 + i * 8.6
        c.append(pz([(x, -11.5), (x + 5.0, -11.5), (x + 8.0, 11.5), (x + 3.0, 11.5)], z - 9, z + 9))
    return corta(p, c)


def presilha_cabo():
    h, k = CABO_A + WALL, CLIP_C / 2
    y0, y1 = -CLIP_ABA / 2, CLIP_ABA / 2 + CABO_L + WALL
    p = bx(-k, k, y0, y1, 0, h, .6) - bx(-k - 1, k + 1, CLIP_ABA / 2, CLIP_ABA / 2 + CABO_L, -1, CABO_A)
    p = p + bx(-1.5, 1.5, CLIP_ABA / 2, CLIP_ABA / 2 + CABO_L, CABO_A - FRISO, CABO_A + .1)
    return p - cz(SCREW_M3 / 2, -5, 20)


# ============================================================ torre
TXR = SHOULDER_X + PX0          # face traseira do pedestal
TCL = (TXR - 12.0, 8.0, 32.0, 52.0, 64.0)     # bloco da presilha: x0, y0, y1, z0, z1
TINS = (TXR - 6.0, 14.0)


def turret():
    t = TURRET_T
    W = SH_OFF + PKY
    xf = SHOULDER_X + PKX1 + 6.0
    disco = hull(cz(TURRET_R, 0, t - 1.6), cz(TURRET_R - 1.6, 0, t))
    topo = chanfro(TXR, xf, -W, W, 4.0)
    ped = pz(topo, t - 1, SHOULDER_Z - PZ + 1)
    saia = loft(chanfro(TXR - 9, xf + 9, -W - 7, W + 7, (22, 20, 20, 22)), t - .5, topo, t + 19)
    bols = [bolso().translate((SHOULDER_X, s * SH_OFF, SHOULDER_Z)) for s in (1, -1)]
    # paredes entre os dois bolsos (frente e tras), ate o topo das tampas
    c = SHOULDER_X
    g = SH_OFF - PKY - .3
    zb, zt = SHOULDER_Z - PZ, SHOULDER_Z + PKZ
    meio = []
    for xa, xb in ((c + PX0 + .8, c + PKX0), (c + PKX1, c + PX1 - 2.6)):
        meio += [bx(xa, xb, -g - 1, g + 1, zb, zt - .1), bx(xa, xb, -g, g, zt - 1, zt + 3)]
    meio.append(bx(c + PX0 + .8, c + PX1 - 2.6, -g - 1, g + 1, zb, SHOULDER_Z - PKZ))
    x0, y0, y1, z0, z1 = TCL
    clip = hull(bx(x0, TXR + 1, y0, y1, z0, z1, 1.2), bx(TXR, TXR + 1, y0 + 2, y1 - 2, z0 - 12, z1 - 2))
    s = uniao(disco, cz(HUB_R, -HUB_H, 1), ped, saia, bols, meio, clip)
    cut = [cz(10.5, -HUB_H + PISO, SHOULDER_Z), cz(HORN_CTR / 2, -HUB_H - 1, 0)]
    for a in A45:
        x, y = pol(HORN_PCD / 2, a)
        cut.append(cz(SCREW_M3 / 2, -HUB_H - 1, 0, x, y))
        X, Y = pol(LS_R, a)
        cut.append(pz(oblongo(22, 4.6), -1, 20).rotate((0, 0, a)).translate((*pol(LS_R + 4, a), 0)))
        cut.append(pz(oblongo(18, 9.5), t, 30).rotate((0, 0, a)).translate((X + np.sign(X) * 1.0, Y + np.sign(Y) * 1.0, 0)))
    # cabos: canal central -> poco do eixo -> duto -> base; e saida para tras rumo ao braco
    cut.append(cz(DUTO_R, -1, 22, DUTO_X, 0))
    cut.append(hull(bx(DUTO_X - DUTO_R, 0, -4.5, 4.5, 8, 17), bx(DUTO_X - DUTO_R + 4.5, 0, -.5, .5, 8, 21)))
    cut.append(bx(TXR - 1, c + PKX0 + 1, -6, 6, SHOULDER_Z - PKZ, SHOULDER_Z - PKZ + 9))
    cut.append(cz(INSERT_M3 / 2, z1 - INSERT_H, z1 + 1, *TINS))
    return corta(s, cut)


def arco_torre():
    """Mostrador laranja sobre o disco (4x): encosta entre os parafusos do rolamento. Fita VHB."""
    t = TURRET_T
    a = hull(cz(64.6, t, t + 1.4), cz(63.2, t, t + 2.6)) - cz(57.0, t - 1, t + 9)
    lim = 30.0
    b = [(0, 0), pol(90, -lim), (100, 0), pol(90, lim)]
    a = a ^ pz(b, 0, 40)
    f = [bx(60.6 if k % 3 else 58.6, 70, -.6, .6, t + 1.4, 20).rotate((0, 0, 5 * k)) for k in range(-5, 6)]
    return corta(a, f)


# ============================================================ base
def contorno(d=0.0, topo=True):
    x0, x1, y0, y1 = TOPO if topo else FUNDO
    c = np.array(CH_TOPO if topo else CH_FUNDO, float) - d * (2 - np.sqrt(2))
    return chanfro(x0 + d, x1 - d, y0 + d, y1 - d, tuple(c))


GIRO_Z = SHELL_Z + ACR + LS_T - HUB_H - HM - GAP      # centro do servo de giro no referencial da carcaca


def _lado(z):
    """y externo da lateral e x externo da frente na altura z."""
    k = z / SHELL_Z
    return FUNDO[3] + (TOPO[3] - FUNDO[3]) * k, FUNDO[1] + (TOPO[1] - FUNDO[1]) * k


def base_shell():
    Z = SHELL_Z
    s = loft(contorno(0, False), 0, contorno(0, True), Z)
    dentro0 = contorno(SW, False) 
    s = s - loft(dentro0, WALL - .0, contorno(SW, True) , Z + .01)
    zc = GIRO_Z
    add = [cz(5.5, WALL - .5, Z, x, y) for x, y in COLUNAS]
    yw = SV_W / 2 + TOL
    zt = zc + 6.0
    add.append(bx(PKX0 - WALL, PKX1 + WALL, -yw - WALL, yw + WALL, WALL - .5, zt, .8))
    add += [cz(3.4, WALL - .5, WALL + 6, UNO_O[0] + x, UNO_O[1] + y) for x, y in UNO_HOLES]
    casco = loft(contorno(0, False), 0, contorno(0, True), Z)
    s = uniao(s, uniao(add) ^ casco)
    # berco: vazado ate o piso, com 2 degraus de apoio (os conectores ficam livres embaixo)
    cav = bx(PKX0, PKX1, -yw, yw, WALL, Z)
    apoio = [bx(PKX0 - 1, -31.0, -yw - 1, yw + 1, WALL - 1, zc - 16.0), bx(4.6, PKX1 + 1, -yw - 1, yw + 1, WALL - 1, zc - 14.5)]
    s = uniao(s - cav, apoio)
    cut = [bx(-25, 0, -yw - 9, yw + 9, WALL, zc - 18.5)]                  # portas dos plugues, dos 2 lados
    for x, y in COLUNAS:
        cut += [cz(INSERT_M3 / 2, Z - 9, Z + 1, x, y), cz(INSERT_M3 / 2, -1, 9, x, y)]
    cut += [cz(PILOT_M3 / 2, WALL - 1.2, WALL + 9, UNO_O[0] + x, UNO_O[1] + y) for x, y in UNO_HOLES]
    xr = TOPO[0]
    cut.append(cx(6.0, xr - 5, xr + 8, -40, 26))                          # jack 12 V (painel de 3,5 mm)
    cut.append(bx(xr - 5, xr + SW + 1, 42, 66, 8, 34))                   # janela USB
    for sy in (1, -1):                                                     # grelhas laterais inclinadas
        for x in list(np.arange(-58, -21, 9.0)) + list(np.arange(6, 43, 9.0)):
            cut.append(py([(x, 13), (x + 4.4, 13), (x + 16.4, 39), (x + 12, 39)], min(sy * 76, sy * 95), max(sy * 76, sy * 95)))
    # rebaixo da faixa laranja da frente
    cut.append(_faixa(0.0, .8))
    return corta(s, cut)


FAIXA = (-58.0, 58.0, 13.0, 41.0)


def _faixa(d, fundo, fora=5.0):
    """Placa no plano inclinado da frente; fundo = quanto entra na parede, fora = quanto sai."""
    y0, y1, z0, z1 = FAIXA
    p = [(y0 + d, z0 + 8), (y0 + 8, z0 + d), (y1 - 8, z0 + d), (y1 - d, z0 + 8), (y1 - 14, z1 - d), (y0 + 14, z1 - d)]
    zm = (z0 + z1) / 2
    ang = np.degrees(np.arctan2(FUNDO[1] - TOPO[1], SHELL_Z))
    s = px([(y, (z - zm)) for y, z in p], -fundo, fora)
    return s.rotate((0, -ang, 0)).translate((_lado(zm)[1], 0, zm))


def faixa_frente():
    """Placa laranja da frente com MK I vazado. Fita VHB no rebaixo de 0,8 mm."""
    zm = (FAIXA[2] + FAIXA[3]) / 2
    ang = np.degrees(np.arctan2(FUNDO[1] - TOPO[1], SHELL_Z))
    s = _faixa(.3, .75, 1.8)
    L = []

    def tr(y0, z0, y1, z1, w=3.4):
        v = np.array([y1 - y0, z1 - z0], float); v /= np.hypot(*v); n = np.array([-v[1], v[0]]) * w / 2
        a, b = np.array([y0, z0]), np.array([y1, z1])
        L.append(px([tuple(a - n), tuple(b - n), tuple(b + n), tuple(a + n)], -3, 6))
    h = 7.0
    tr(-27, -h, -27, h); tr(-11, -h, -11, h); tr(-26.6, h - 1.0, -19, -2.5); tr(-11.4, h - 1.0, -19, -2.5)      # M
    tr(-3, -h, -3, h); tr(-2, -1, 8, h - .6); tr(1, .8, 8.6, -h + .6)                                           # K
    tr(21, -h, 21, h)                                                                                          # I
    L += [px([(y, -7), (y + 3, -7), (y + 9, 7), (y + 6, 7)], .9, 6) for y in (30, 36)]
    L += [px([(y, -7), (y + 3, -7), (y - 3, 7), (y - 6, 7)], .9, 6) for y in (-39, -45)]
    corte = uniao(L).rotate((0, -ang, 0)).translate((_lado(zm)[1], 0, zm))
    return s - corte


def lid_2d():
    furos = [(x, y, SCREW_M3) for x, y in COLUNAS] + [(0, 0, 62.0), (*ESTOP_XY, ESTOP_D)]
    ras = [(*pol(LS_R, a), 14, 4.6, a) for a in (0, 90, 180, 270)]
    ras += [(x, y, 24, 4.2, 90) for x in (-82.5, -75.0) for y in (-36.0, 0.0, 36.0)]
    lin = []
    for k in range(-27, 28):            # mostrador do giro, +-135 graus
        a = 5 * k
        if abs(a - np.degrees(np.arctan2(ESTOP_XY[1], ESTOP_XY[0]))) < 19:
            continue
        r1 = 69.0
        r2 = 74.5 if k % 9 == 0 else 72.8 if k % 3 == 0 else 71.2
        lin.append((*pol(r1, a), *pol(r2, a)))
    txt = [("MK I", 72, 58, 9), ("STOP", ESTOP_XY[0] - 1, ESTOP_XY[1] + 24.5, 4)]
    return dict(contorno=contorno(0, True), furos=furos, rasgos=ras, linhas=lin, texto=txt, marcas=[])


def plate_2d():
    x0, x1, y0, y1 = FUNDO
    xt = x0 - CAUDA
    out = [(xt + 12, y0 + 14), (x0 - 12, y0 + 14), (x0 + 14, y0), (x1 - 22, y0), (x1, y0 + 22), (x1, y1 - 22), (x1 - 22, y1),
           (x0 + 14, y1), (x0 - 12, y1 - 14), (xt + 12, y1 - 14), (xt, y1 - 26), (xt, y0 + 26)]
    furos = [(x, y, SCREW_M3) for x, y in COLUNAS]
    m = [(x0 - 50, s * 56, 26, 26) for s in (1, -1)]
    return dict(contorno=np.array(out, float), furos=furos, rasgos=[], linhas=[], marcas=m,
                texto=[("GRAMPO", x0 - 50, s * 56, 4.5) for s in (1, -1)])


def chapa(d):
    s = pz(d["contorno"], 0, ACR)
    c = [cz(D / 2, -1, ACR + 1, x, y) for x, y, D in d["furos"]]
    c += [pz(oblongo(l, w), -1, ACR + 1).rotate((0, 0, a)).translate((x, y, 0)) for x, y, l, w, a in d["rasgos"]]
    return corta(s, c)


def base_lid():
    return chapa(lid_2d())


def base_plate():
    return chapa(plate_2d())


PES = [(-81.5, 55.0), (-81.5, -55.0), (66.0, 71.0), (66.0, -71.0), (-140.0, 56.0), (-140.0, -56.0)]


def pe_tpu():
    """Pe de TPU (6x), fita VHB: as cabecas M3 de baixo ficam 3 mm para fora da placa e ela nao assentava."""
    return hull(cz(11, 0, 1.0), cz(11, 3.0, PE_H), cz(10, 0, PE_H))


# ============================================================ garra
STL_G = os.path.join(RAIZ, "99_arquivo", "v0.2c", "03_garra")
FL_X = 40.7                       # parafusos da flange (v0.2c: 39,75; o servo real comia a parede)
FL = [(FL_X, 9.0), (FL_X, -9.0), (-39.0, 0.0)]


@lru_cache(None)
def _gstl(n):
    """STL da garra aprovada (v0.2c). So do arquivo: os de 01_imprimir ja levam as mudancas da v0.3."""
    return de_stl(os.path.join(STL_G, n + ".stl"))


def garra_base():
    """Garfo do punho + ponte + caixa do servo da garra. Referencial da garra (eixo do servo em Z)."""
    zf, zj = G_FUNDO, -G_EIXO
    cx0, cx1, yw = -SV_EIXO - TOL, SV_L - SV_EIXO + TOL, SV_W / 2 + TOL
    bx0, bx1, by = cx0 - WALL, 46.2, yw + WALL
    add = [pz(chanfro(bx0, bx1, -by, by, 2.0), zf - WALL, 0)]
    # aba do 3o parafuso, com mao-francesa de 45 graus
    add.append(hull(bx(-45.5, bx0 + 1, -6.5, 6.5, -9, 0, .01), bx(bx0, bx0 + 1, -6.5, 6.5, -34, 0, .01)))
    # garfo do punho: eixo em X; reaproveita garfo() (junta em Y, elo em +X)
    ga, gc = garfo(CLV_IN, {1: HL, -1: HM})
    m = np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, zj], [0, 0, 0, 1.0]])
    add += [em(g, m) for g in ga]
    cut = [em(g, m) for g in gc]
    add.append(hull(bx(-27.5, 27.5, -PZ, PZ, zf - G_PONTE, zf - 1, 2.0), bx(-13.5, 27.5, -by, by, zf - 1, zf + 5)))
    s = uniao(add)
    cut.append(bx(cx0, cx1, -yw, yw, zf, 5))
    s = corta(s, cut)
    zc = G_SVZ
    s = uniao(s, bx(31.0, cx1 + 1, -yw - 1, yw + 1, zf - 1, zc - 16.0), bx(cx0 - 1, -4.6, -yw - 1, yw + 1, zf - 1, zc - 14.5))
    c2 = [bx(9.4, 22.5, -30, CON_Z + 1.2, zf - 6.6, zf + 1)]                # plugues: poco e saida para -Y (barriga)
    c2 += [cz(INSERT_M3 / 2, -INSERT_H, 1, x, y) for x, y in FL]
    c2.append(cx(INSERT_M3 / 2, bx1 - INSERT_H, bx1 + 1, -3.0, -20.0))      # presilha do cabo
    for sy in (1, -1):                                                        # laterais da caixa em trelica
        for t in _tri(-7.0, 32.0, -31.0, -11.5, 4):
            c2.append(py(t, min(sy * 10, sy * 30), max(sy * 10, sy * 30)))
    c2.append(bx(cx1 + WALL, 60, -30, 30, zf - 20, -25.8))                    # parede da presilha: fina abaixo dela
    c2.append(py([(-39.5, -9.0), (bx0 - 3.6, -9.0 ), (bx0 - 3.6, -24.0)], -10, 10))      # mao-francesa vazada
    zp = zf - WALL - .2                                                       # ponte: caixas abertas para o lado do punho
    for xa, xb in ((-21.5, -11.3), (-7.9, 5.9)):
        for ya, yb in ((-PZ + 3.4, -1.7), (1.7, PZ - 3.4)):
            c2.append(bx(xa, xb, ya, yb, zf - G_PONTE - 1, zp))
            if xa > -10: c2.append(bx(-3.9, xb, ya, yb, zp - 1, zf + 1))      # e o piso da caixa, onde o servo nao apoia
    c2.append(bx(cx1 + WALL, 60, -30, -8.4, -26, -INSERT_H - WALL))           # alivios em volta dos insertos da flange
    c2.append(bx(cx1 + WALL, 60, -3.5, 3.5, -14.6, 1))
    return corta(s, c2)


def carcaca():
    """Carcaca aprovada + reforco do lado longo, 2 furos deslocados 0,95 mm e orelhas integradas."""
    s = _gstl("carcaca")
    by = SV_W / 2 + TOL + WALL
    s = uniao(s, bx(33, 46.2, -by, by, 0, WALL) - cz(35, -1, 20), [cz(1.75, 0, WALL, 39.75, y) for y in (9, -9)])
    saia = []
    for a in (30, 150, 270):
        x, y = pol(37.5, a)
        web = hull(cz(5.5, 0, 9, x, y), *[cz(.6, 0, 9, *pol(33.9, a + d)) for d in (-24, 24)])
        saia.append(corta(web, cz(32.5, -1, 20), cz(INSERT_M3 / 2, 2.5, 10, x, y)))
    s = uniao(s, saia)
    raios = mf.CrossSection([[(-1.8, 0), (1.8, 0), (1.8, 60), (-1.8, 60)]])
    tira = uniao2d([raios.rotate(60 * k) for k in range(6)])
    jan = _janela(_circ(29.0) - _circ(12.0 + WALL + .4), tira, 0.0)           # fundo com 6 raios
    return corta(s, [cz(SCREW_M3 / 2, -1, 5, x, y) for x, y in FL[:2]], M.extrude(jan, 10).translate((0, 0, -5)))


def uniao2d(l):
    a = l[0]
    for b in l[1:]: a = a + b
    return a


def placa_guia():
    """Placa-guia aprovada com 3 janelas entre as guias (folga de 4 mm ate cada guia)."""
    s = _gstl("placa_guia")
    solido = s.slice(12.0)
    guias = _circ(33.0) - solido
    jan = _janela(_circ(35.0 - 4.0), guias, 4.0)
    return s - M.extrude(jan, 20).translate((0, 0, 2))


def disco_espiral():
    """Disco aprovado + calco de 1,6 mm no lado do horn e rebaixo das cabecas (antes batiam na placa-guia)."""
    s = _gstl("disco_espiral")
    s = uniao(s, cz(10.0, 3.5 - G_CALCO, 3.6))
    c = [cz(3.3, 0, 9), cz(4.2, 5.5, 9)]
    for k in range(4):
        x, y = pol(HORN_PCD / 2, 35 + 90 * k)
        c += [cz(SCREW_M3 / 2, 0, 9, x, y), cz(HEAD_M3 / 2, 5.5, 9, x, y)]
    rasgos = _circ(30.0) - _gstl("disco_espiral").slice(5.5)
    jan = _janela(_circ(31.0 - WALL) - _circ(10.4 + WALL), rasgos, WALL)      # alivio entre os rasgos da espiral
    return corta(s, c, M.extrude(jan, 9))


# ============================================================ peca de teste
def teste_garfo():
    """Teste da junta (imprimir ANTES do braco): um garfo curto para o bolso_teste."""
    add, cut = garfo(CLV_IN, {1: HL, -1: HM}, False)
    return corta(uniao(add), cut, bx(BR0 - 1, BR1 + 3, -7, 7, -5, 5))


def teste_bolso():
    """Bolso do servo sozinho, identico ao do braco e do antebraco (com a passagem do cabo)."""
    return bolso() - bx(PX0 - 1, PKX0 + 1, 10.5, PKY + 1, -9.5, .5)
