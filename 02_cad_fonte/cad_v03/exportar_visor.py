"""Gera a cena (JSON) para o visor 3D e as imagens. Uso: python exportar_visor.py saida.json"""
import sys, json, base64
import numpy as np
import montagem as A
from solido import tm
from params import *


def main(path):
    geo, cena, idx = [], [], {}
    for n, s, g, c, imp in A.itens():
        if n == "plugue":
            continue
        t = tm(s)
        v = np.round(t.vertices * 100).astype(np.int32)
        cena.append(dict(n=n, g=g, c=[round(x, 3) for x in c], p=imp,
                         v=base64.b64encode(np.asarray(v, "<i2").tobytes()).decode(),
                         f=base64.b64encode(np.asarray(t.faces, "<u2").tobytes()).decode()))
        assert abs(v).max() < 32767 and len(v) < 65535
    meta = dict(pose=A.POSE, lim=A.LIM, L1=L1, L2=L2, zt=A.ZT, sx=SHOULDER_X, sz=SHOULDER_Z, mesa=-PE_H)
    with open(path, "w") as f:      # lista: 1a linha = medidas, depois uma peca por linha
        f.write("[" + ",\n".join(json.dumps(k) for k in [meta] + cena) + "]")


main(sys.argv[1])
