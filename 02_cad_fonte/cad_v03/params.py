"""
Parametros do MK I v0.3 (22/12/2026). Tudo em milimetros.

O servo agora usa as medidas da ficha oficial ST-3215-C018 (desenho das paginas 6 e 7).
Linhas marcadas CONFERIR ainda sao hipotese: a peca teste_junta existe para confirma-las.
"""
# ---------------- fabricacao
TOL = 0.25            # folga por face em encaixes (cupom)
WALL = 3.2            # parede estrutural
INSERT_M3 = 4.2       # furo do inserto M3 x 5,7 (OD 4,6)
INSERT_L = 5.7
INSERT_H = INSERT_L + 0.8
SCREW_M3 = 3.4
PILOT_M3 = 2.6
HEAD_M3 = 6.2         # rebaixo para cabeca DIN 912 (5,5 x 3,0)

# ---------------- servo STS3215-C018 (ficha oficial)
SV_L, SV_W = 45.23, 24.73
SV_EIXO = 10.11       # eixo ate a ponta da frente (protojoint.ai; a ficha nao cota)
SV_H29 = 29.0         # altura em volta do eixo
SV_H32 = 32.0         # altura do corpo
SV_RES_M, SV_RES_L = 17.03, 17.80   # ressaltos: lado do motor e lado livre, a partir do centro
SV_DEGRAU = -5.5      # x onde o corpo passa de 29 para 32 mm
HORN_D, HORN_PCD = 19.95, 14.0
HM = 19.0             # centro do corpo ate a face do horn do motor (14,5 + 4,5)
HL = 17.6             # centro do corpo ate a face do horn livre (14,5 + 3,1)
PINO_L = 18.6         # ponta do pino do lado livre
CON_X = (-16.8, -11.4)    # conectores 5264, na face do lado livre
CON_Z = 10.4
PLUG = 6.5            # CONFERIR: quanto o plugue + fio sobra para fora do corpo de 32 mm
SV_MASS = 55.0

# ---------------- bolso do servo (torre, braco e antebraco)
PKX0 = -(SV_L - SV_EIXO) - TOL
PKX1 = SV_EIXO + TOL
PKZ = SV_W / 2 + TOL
WALL_B, WALL_F = 10.6, 10.4
PX0, PX1 = PKX0 - WALL_B, PKX1 + WALL_F
XF, XB = PKX1 + WALL_F / 2, PKX0 - WALL_B / 2      # insertos da tampa do servo
PKY = 19.25           # meia largura externa do bolso e da viga
RID_Y32 = SV_H32 / 2 + TOL     # frisos que centram o corpo em Y
RID_Y29 = SV_H29 / 2 + TOL
RID_H = 1.4           # altura dos frisos (ficam fora do horn e dos conectores)
FRONT_R = 25.0

# ---------------- garfos
PISO = 5.6            # material entre a cabeca do parafuso e o horn: M3x8 entra 2,4 mm
GAP = 0.05            # folga por lado entre garfo e horn
CLV_IN = 22.5         # face interna da placa: deixa PLUG livre sobre os conectores
CLV_T = 5.0
CLV_R = 24.0
BOSS_R = 10.2         # ressalto que encosta no horn
HORN_CTR = 6.6
BR0, BR1 = 26.0, 36.0 # ponte
ANEL_T = 2.5          # anel laranja

# ---------------- elos
BEAM_H = 34.0
PZ = BEAM_H / 2
CH_TOP, CH_BOT = 7.0, 3.0
L1, L2 = 160.0, 150.0
ARM_T = 2.4           # placa laranja

# ---------------- ombro e torre
SH_OFF = 23.0         # centro de cada servo do ombro: 13 mm livres entre os corpos para os plugues
SH_IN = 43.25         # face interna das placas do garfo do braco
SHOULDER_X, SHOULDER_Z = 12.0, 56.0
TURRET_R, TURRET_T = 66.0, 6.0
HUB_R, HUB_H = 14.0, 16.0
LS_SIZE, LS_T, LS_HOLE = 102.0, 8.0, 63.0     # CONFERIR: lazy susan de 4"
LS_R = 59.0
DUTO_X, DUTO_R = -22.0, 5.5

# ---------------- base
SHELL_Z = 55.0
ACR = 6.35
TOPO = (-90.0, 94.0, -82.0, 82.0)      # contorno da tampa
FUNDO = (-90.0, 104.0, -90.0, 90.0)    # contorno da placa
CH_TOPO, CH_FUNDO = (10, 10, 10, 10), (14, 22, 22, 14)
SW = 3.5                               # parede da carcaca (inclinada)
CAUDA = 75.0
ESTOP_XY, ESTOP_D = (70.0, -57.0), 22.5
UNO_O = (-76.0, 18.0)
UNO_HOLES = [(13.97, 2.54), (15.24, 50.8), (66.04, 7.62), (66.04, 35.56)]
COLUNAS = [(83.0, 71.0), (-81.5, 73.0), (-81.5, -73.0), (84.0, -33.0)]
PE_H = 5.0

# ---------------- presilhas de cabo (iguais a v0.2)
CABO_L, CABO_A, FRISO, CLIP_ABA, CLIP_C = 8.0, 3.0, 0.6, 10.0, 10.0
CABO_Y0, NOTCH_L = 5.0, 10.0

# ---------------- garra (mecanismo da v0.2, aprovado)
G_CALCO = 1.6         # ressalto embaixo do disco espiral
G_SVZ = -17.15        # centro do servo no referencial da garra
G_FUNDO = -35.9       # face da ponte
G_PONTE = 11.0
G_EIXO = -G_FUNDO + G_PONTE + BR0      # eixo do punho ate z=0 da garra
