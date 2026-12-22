"""Exporta o MK I v0.3 para fabricar. Uso: python exportar.py <pasta 01_imprimir>

STL em mm, ja virados na posicao de impressao (z = 0 na mesa, centrados). O sufixo _xN e a quantidade.
Laser: SVG e DXF da tampa e da placa, com CORTAR (vermelho) e GRAVAR (preto).
Cada arquivo e relido do disco e conferido: estanque, volume igual ao do CAD, cabe em 220 x 220.
"""
import os, sys, json
import numpy as np
import trimesh
import parts as P
from params import *
from solido import *

MX = lambda s: s.mirror((0, 1, 0))
VIRA = (180, 0, 0)
# (pasta, nome, funcao, rotacao para a mesa, qtd, cor, suporte?)
LISTA = [
    ("00_teste_primeiro", "teste_bolso", P.teste_bolso, None, 1, "qualquer (mesmo filamento do braco)", False),
    ("00_teste_primeiro", "teste_garfo", P.teste_garfo, None, 1, "qualquer (mesmo filamento do braco)", True),
    ("01_base", "base_shell", P.base_shell, None, 1, "preto", True),
    ("01_base", "turret", P.turret, None, 1, "preto", True),
    ("01_base", "arco_torre", P.arco_torre, None, 4, "laranja", False),
    ("01_base", "faixa_frente", P.faixa_frente, "faixa", 1, "laranja", False),
    ("01_base", "pe_TPU", P.pe_tpu, VIRA, 6, "TPU 95A", False),
    ("02_braco", "upper_arm", P.upper_arm, None, 1, "preto", True),
    ("02_braco", "forearm", P.forearm, None, 1, "preto", True),
    ("02_braco", "servo_cap", P.servo_cap, VIRA, 4, "preto", False),
    ("02_braco", "upper_cover", lambda: P.belly_cover(L1), None, 1, "preto", False),
    ("02_braco", "fore_cover", lambda: P.belly_cover(L2), None, 1, "preto", False),
    ("02_braco", "upper_armor_L", lambda: P.armor(L1, P.INI1), (-90, 0, 0), 1, "laranja", False),
    ("02_braco", "upper_armor_R", lambda: MX(P.armor(L1, P.INI1)), (90, 0, 0), 1, "laranja", False),
    ("02_braco", "fore_armor_L", lambda: P.armor(L2, P.INI2), (-90, 0, 0), 1, "laranja", False),
    ("02_braco", "fore_armor_R", lambda: MX(P.armor(L2, P.INI2)), (90, 0, 0), 1, "laranja", False),
    ("02_braco", "upper_friso", lambda: P.friso(L1, P.INI1), None, 1, "laranja", False),
    ("02_braco", "fore_friso", lambda: P.friso(L2, P.INI2), None, 1, "laranja", False),
    ("02_braco", "anel_junta", P.anel_junta, (-90, 0, 0), 6, "laranja", False),
    ("03_garra", "garra_base", P.garra_base, VIRA, 1, "preto", True),
    ("03_garra", "carcaca", P.carcaca, None, 1, "preto", False),
    ("03_garra", "disco_espiral", P.disco_espiral, VIRA, 1, "laranja", False),
    ("04_cabos", "presilha_cabo", P.presilha_cabo, (0, 90, 0), 7, "preto", False),
] 
IGUAIS = ["placa_guia"] + ["mordente_%d" % i for i in (1, 2, 3)] + ["ponta_TPU_%d" % i for i in (1, 2, 3)]


def na_mesa(s, rot):
    if rot == "faixa":
        rot = (0, -90 + np.degrees(np.arctan2(FUNDO[1] - TOPO[1], SHELL_Z)), 0)
    if rot is not None:
        s = s.rotate(rot)
    b = s.bounding_box()
    return s.translate((-(b[0] + b[3]) / 2, -(b[1] + b[4]) / 2, -b[2]))


def balanco(t):
    """Area (mm2) que olha para baixo a mais de 50 graus da vertical e nao esta na mesa."""
    n, c, a = t.face_normals, t.triangles_center, t.area_faces
    return float(a[(n[:, 2] < -.766) & (c[:, 2] > .3)].sum())


def stls(raiz):
    out = []
    for pasta, nome, f, rot, q, cor, sup in LISTA:
        s = na_mesa(f(), rot)
        arq = os.path.join(raiz, pasta, nome + ("_x%d" % q if q > 1 else "") + ".stl")
        os.makedirs(os.path.dirname(arq), exist_ok=True)
        tm(s).export(arq)
        t = trimesh.load(arq); t.merge_vertices()
        d = t.bounds[1] - t.bounds[0]
        r = dict(arquivo=pasta + "/" + os.path.basename(arq), qtd=q, cor=cor, suporte=sup, medidas=d.round(1).tolist(),
                 cm3=round(float(t.volume) / 1000, 1), area_mesa_cm2=round(float(t.area_faces[(t.face_normals[:, 2] < -.99) & (t.triangles_center[:, 2] < .05)].sum()) / 100, 1),
                 balanco_cm2=round(balanco(t) / 100, 1))
        assert t.is_watertight, nome
        assert abs(t.volume - s.volume()) < max(.001 * s.volume(), 1), nome
        assert d[0] <= 220 and d[1] <= 220 and d[2] <= 220, nome
        out.append(r); print(r)
    return out


# ------------------------------------------------------------------ laser
def _rot(x, y, l, w, a):
    c, s = np.cos(np.radians(a)), np.sin(np.radians(a))
    return [(x + u * c - v * s, y + u * s + v * c) for u, v in oblongo(l, w, 24)]


def svg(d, arq, titulo):
    p = np.array(d["contorno"]); lo, hi = p.min(0) - 5, p.max(0) + 5
    W, H = hi - lo
    X = lambda q: "%.3f,%.3f" % (q[0] - lo[0], hi[1] - q[1])
    pol = lambda q, c: '<polygon class="%s" points="%s"/>' % (c, " ".join(X(k) for k in q))
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="%.3fmm" height="%.3fmm" viewBox="0 0 %.3f %.3f">' % (W, H, W, H),
         "<title>%s</title>" % titulo, "<style>.c{fill:none;stroke:#f00;stroke-width:.1}.g{fill:none;stroke:#000;stroke-width:.4}text{fill:#000;font-family:Arial,sans-serif;font-weight:bold;text-anchor:middle}</style>",
         pol(p, "c")]
    for x, y, D in d["furos"]:
        o.append('<circle class="c" cx="%.3f" cy="%.3f" r="%.3f"/>' % (x - lo[0], hi[1] - y, D / 2))
    o += [pol(_rot(*r), "c") for r in d["rasgos"]]
    for a, b, c, e in d["linhas"]:
        o.append('<polyline class="g" points="%s %s"/>' % (X((a, b)), X((c, e))))
    for x, y, w, h in d["marcas"]:
        o.append(pol([(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)], "g"))
    for t, x, y, h in d["texto"]:
        o.append('<text x="%.3f" y="%.3f" font-size="%.2f">%s</text>' % (x - lo[0], hi[1] - y + h * .35, h, t))
    open(arq, "w", encoding="utf-8").write("\n".join(o + ["</svg>"]))


def dxf(d, arq):
    import ezdxf
    doc = ezdxf.new("R2010"); doc.units = ezdxf.units.MM
    doc.layers.add("CORTAR", color=1); doc.layers.add("GRAVAR", color=7)
    m, c, g = doc.modelspace(), {"layer": "CORTAR"}, {"layer": "GRAVAR"}
    m.add_lwpolyline([tuple(p) for p in d["contorno"]], close=True, dxfattribs=c)
    for x, y, D in d["furos"]: m.add_circle((x, y), D / 2, dxfattribs=c)
    for r in d["rasgos"]: m.add_lwpolyline(_rot(*r), close=True, dxfattribs=c)
    for a, b, e, f in d["linhas"]: m.add_line((a, b), (e, f), dxfattribs=g)
    for x, y, w, h in d["marcas"]:
        m.add_lwpolyline([(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)], close=True, dxfattribs=g)
    for t, x, y, h in d["texto"]:
        m.add_text(t, height=h * .7, dxfattribs=g).set_placement((x, y), align=ezdxf.enums.TextEntityAlignment.MIDDLE_CENTER)
    doc.saveas(arq)
    # confere relendo: nada para fora do contorno e distancia minima entre cortes
    from shapely.geometry import Polygon, Point
    r = ezdxf.readfile(arq).modelspace()
    pol = [Polygon([q[:2] for q in e.get_points()]) for e in r.query('LWPOLYLINE[layer=="CORTAR"]')]
    fur = pol[1:] + [Point(e.dxf.center.x, e.dxf.center.y).buffer(e.dxf.radius, 64) for e in r.query("CIRCLE")]
    fora = pol[0]
    assert all(fora.contains(k) for k in fur)
    borda = min(fora.exterior.distance(k) for k in fur)
    entre = min([a.distance(b) for i, a in enumerate(fur) for b in fur[i + 1:]])
    b = fora.bounds
    return dict(arquivo=os.path.basename(arq), medidas=[round(b[2] - b[0], 1), round(b[3] - b[1], 1)], cortes=len(fur) + 1,
                furo_ate_borda=round(borda, 1), entre_furos=round(entre, 1))


def laser(raiz):
    p = os.path.join(raiz, "05_laser_acrilico"); os.makedirs(p, exist_ok=True)
    out = []
    for f, n, t in ((P.lid_2d, "base_lid_preta_6mm", "MK I v0.3 - tampa da base - acrilico preto 6 mm"),
                    (P.plate_2d, "base_plate_preta_6mm", "MK I v0.3 - placa da base - acrilico preto 6 mm")):
        d = f(); svg(d, os.path.join(p, n + ".svg"), t); out.append(dxf(d, os.path.join(p, n + ".dxf"))); print(out[-1])
    return out


if __name__ == "__main__":
    r = dict(stl=stls(sys.argv[1]), laser=laser(sys.argv[1]))
    if len(sys.argv) > 2:
        json.dump(r, open(sys.argv[2], "w"), indent=1, ensure_ascii=False)
