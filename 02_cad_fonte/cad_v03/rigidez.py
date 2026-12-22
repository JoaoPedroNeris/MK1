"""Tensao e flecha dos elos por elementos finitos (cubos de 1,6 mm). Uso: python rigidez.py [saida.json]

Cada peca e presa nos horns do garfo e recebe, no bolso do servo seguinte, o peso e o momento do braco
esticado com CARGA g (a tampa do servo entra como parte da peca, porque fecha o bolso com 3 parafusos), multiplicados por DIN (arranque e parada). Considera a peca macica nas paredes:
serve para comparar versoes e ver a ordem de grandeza, nao para prever ruptura entre camadas.
"""
import sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageChops
import scipy.sparse as sp, pyamg
import parts as P, cargas as C
from params import *

H, E, NU = 1.6, 2300.0, .35       # mm, MPa (PLA/PETG impresso, conservador)
CARGA, DIN = 200.0, 2.5


def voxels(s):
    b = np.array(s.bounding_box()); n = np.ceil((b[3:] - b[:3]) / H - 1e-6).astype(int)
    V = np.zeros(n, bool); k = 4
    for i in range(n[2]):
        im = Image.new("1", (n[0] * k, n[1] * k))
        for p in s.slice(b[2] + (i + .5) * H).to_polygons():
            q = Image.new("1", im.size)
            ImageDraw.Draw(q).polygon([tuple(v) for v in ((np.asarray(p) - b[:2]) / H * k - .5)], fill=1)
            im = ImageChops.logical_xor(im, q)
        V[:, :, i] = np.asarray(im).reshape(n[1], k, n[0], k).mean((1, 3)).T > .5
    return V, b[:3]


def ke():
    c = np.array([[x, y, z] for z in (0, 1) for y in (0, 1) for x in (0, 1)], float) * 2 - 1
    l, m = E * NU / (1 + NU) / (1 - 2 * NU), E / 2 / (1 + NU)
    D = np.diag([2 * m] * 3 + [m] * 3); D[:3, :3] += l
    def B(g):
        d = np.array([[c[a, i] * np.prod([1 + c[a, j] * g[j] for j in range(3) if j != i]) / 8 for i in range(3)] for a in range(8)]) * 2 / H
        b = np.zeros((6, 24))
        for a in range(8):
            x, y, z = d[a]; b[:, 3 * a:3 * a + 3] = [[x, 0, 0], [0, y, 0], [0, 0, z], [y, x, 0], [0, z, y], [z, 0, x]]
        return b
    g = 1 / np.sqrt(3); K = np.zeros((24, 24))
    for q in np.array(np.meshgrid(*[[-g, g]] * 3)).reshape(3, -1).T: K += B(q).T @ D @ B(q) * (H / 2) ** 3
    return K, D @ B((0, 0, 0))


def resolve(s, L, F, M):
    """F (N, para baixo) e M (N.mm, eixo Y) no eixo do servo, em x = L."""
    V, o = voxels(s)
    ix = np.argwhere(V); n = np.array(V.shape) + 1
    no = lambda i: i[:, 0] + n[0] * (i[:, 1] + n[1] * i[:, 2])
    cn = np.array([[x, y, z] for z in (0, 1) for y in (0, 1) for x in (0, 1)])
    el = np.stack([no(ix + k) for k in cn], 1); uq, el = np.unique(el, return_inverse=True); el = el.reshape(-1, 8)
    xyz = np.stack([uq % n[0], uq // n[0] % n[1], uq // n[0] // n[1]], 1) * H + o
    K, S = ke(); d = (el[:, :, None] * 3 + np.arange(3)).reshape(-1, 24)
    A = sp.csr_matrix((np.tile(K.ravel(), len(d)), (np.repeat(d, 24, 1).ravel(), np.tile(d, (1, 24)).ravel())))
    fixo = np.hypot(xyz[:, 0], xyz[:, 2]) < 10.0
    zona = (xyz[:, 0] > L + PX0) & (xyz[:, 0] < L + PX1) & (xyz[:, 2] > -PZ) & ((xyz[:, 0] < L + PKX0 + .1) | (xyz[:, 0] > L + PKX1 - .1))
    f = np.zeros((len(uq), 3)); r = xyz[zona] - (L, 0, 0); a = r[:, 0] - r[:, 0].mean()
    f[zona, 2] = -F / zona.sum() - (M - F * r[:, 0].mean()) * a / (a @ a)
    li = np.where(~np.repeat(fixo, 3))[0]; Al, b = A[li][:, li], f.ravel()[li]
    u = np.zeros(3 * len(uq))
    rb = np.zeros((3 * len(uq), 6)); X = xyz - xyz.mean(0)                    # modos rigidos para o multigrid
    for i in range(3): rb[i::3, i] = 1
    rb[1::3, 3], rb[2::3, 3], rb[0::3, 4], rb[2::3, 4], rb[0::3, 5], rb[1::3, 5] = -X[:, 2], X[:, 1], X[:, 2], -X[:, 0], -X[:, 1], X[:, 0]
    ml = pyamg.smoothed_aggregation_solver(Al.tobsr((3, 3)), B=rb[li], strength=("symmetric", {"theta": 0.0}), max_coarse=300)
    u[li] = ml.solve(b, tol=1e-6, accel="cg", maxiter=200)
    assert np.linalg.norm(Al @ u[li] - b) < 1e-4 * np.linalg.norm(b)
    t = u[d] @ S.T
    vm = np.sqrt(.5 * ((t[:, 0] - t[:, 1]) ** 2 + (t[:, 1] - t[:, 2]) ** 2 + (t[:, 2] - t[:, 0]) ** 2) + 3 * (t[:, 3:] ** 2).sum(1))
    livre = np.hypot(ix[:, 0] * H + o[0], ix[:, 2] * H + o[2]) > 12
    U = u.reshape(-1, 3)[zona]
    ang = -np.polyfit(a, U[:, 2], 1)[0]
    return dict(cubos=len(ix), tensao_max_MPa=round(float(np.percentile(vm[livre], 99.9)), 2), flecha_mm=round(float(-U[:, 2].mean()), 2), giro_graus=round(float(np.degrees(ang)), 3))


def casos(PP=P):
    g, _ = C.grupos(); G = 9.81e-3 * DIN
    ma, mm = g["ante"][0], g["mao"][0]; xa, xm = g["ante"][1][0], g["mao"][1][0]
    F2 = (mm + CARGA) * G; M2 = (mm * xm + CARGA * C.XP) * G
    F1 = F2 + ma * G; M1 = M2 + F2 * L2 + ma * xa * G
    return dict(upper_arm=resolve(PP.upper_arm() + PP.servo_cap().translate((L1, 0, 0)), L1, F1, M1), forearm=resolve(PP.forearm() + PP.servo_cap().translate((L2, 0, 0)), L2, F2, M2))


if __name__ == "__main__":
    r = casos()
    for k, v in r.items(): print(k, v)
    if len(sys.argv) > 1: json.dump(r, open(sys.argv[1], "w"), indent=1)
