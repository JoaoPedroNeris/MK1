"""Atalhos sobre o manifold3d (booleanas exatas). Milimetros, graus, tudo centrado nos limites dados."""
import numpy as np
import manifold3d as mf
import trimesh

M = mf.Manifold
FN = 96


def bx(x0, x1, y0, y1, z0, z1, c=0.0):
    """Caixa por limites, com chanfro c em todas as arestas."""
    s = np.array([x1 - x0, y1 - y0, z1 - z0], float)
    ctr = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
    if c <= 0:
        return M.cube(tuple(s), True).translate(ctr)
    k = 2 * c
    return M.batch_hull([M.cube((s[0], s[1] - k, s[2] - k), True), M.cube((s[0] - k, s[1], s[2] - k), True),
                         M.cube((s[0] - k, s[1] - k, s[2]), True)]).translate(ctr)


def cz(r, z0, z1, x=0, y=0, r2=None, fn=FN):
    return M.cylinder(z1 - z0, r, r if r2 is None else r2, fn).translate((x, y, z0))


def cy(r, y0, y1, x=0, z=0, r2=None, fn=FN):
    """Cilindro no eixo Y (r em y0, r2 em y1)."""
    return M.cylinder(y1 - y0, r, r if r2 is None else r2, fn).rotate((-90, 0, 0)).translate((x, y0, z))


def cx(r, x0, x1, y=0, z=0, r2=None, fn=FN):
    return M.cylinder(x1 - x0, r, r if r2 is None else r2, fn).rotate((0, 90, 0)).translate((x0, y, z))


def _ccw(p):
    p = np.asarray(p, float)
    a = np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1])
    return p if a > 0 else p[::-1]


def pz(pts, z0, z1):
    """Poligono XY extrudado em Z."""
    return M.extrude(mf.CrossSection([_ccw(pts).tolist()]), z1 - z0).translate((0, 0, z0))


def py(pts, y0, y1):
    """Poligono (x, z) extrudado em Y."""
    p = [(x, -z) for x, z in pts]
    return pz(p, y0, y1).rotate((-90, 0, 0))


def px(pts, x0, x1):
    """Poligono (y, z) extrudado em X."""
    p = [(-z, y) for y, z in pts]
    return pz(p, x0, x1).rotate((0, 90, 0))


def hull(*s):
    return M.batch_hull(list(s))


def loft(p0, z0, p1, z1, e=0.01):
    """Casco convexo entre dois poligonos XY em alturas diferentes."""
    return M.hull_points(np.vstack([np.c_[p0, np.full(len(p0), z0)], np.c_[p1, np.full(len(p1), z1)]]).tolist())


def uniao(*s):
    s = [k for i in s for k in (i if isinstance(i, (list, tuple)) else [i])]
    return M.batch_boolean(s, mf.OpType.Add)


def corta(a, *s):
    s = [k for i in s for k in (i if isinstance(i, (list, tuple)) else [i])]
    return a - M.batch_boolean(s, mf.OpType.Add)


def chanfro(x0, x1, y0, y1, c):
    """Retangulo com cantos chanfrados; c = numero ou (x0y0, x1y0, x1y1, x0y1)."""
    a, b, d, e = (c,) * 4 if np.isscalar(c) else c
    return np.array([(x0 + a, y0), (x1 - b, y0), (x1, y0 + b), (x1, y1 - d), (x1 - d, y1), (x0 + e, y1), (x0, y1 - e), (x0, y0 + a)])


def oblongo(L, w, n=14):
    r, a = w / 2, L / 2 - w / 2
    t = np.radians(np.linspace(-90, 90, n))
    return np.r_[np.c_[a + r * np.cos(t), r * np.sin(t)], np.c_[-a - r * np.cos(t), -r * np.sin(t)]]


def tm(s):
    m = s.to_mesh()
    return trimesh.Trimesh(np.asarray(m.vert_properties)[:, :3], np.asarray(m.tri_verts), process=True)


def de_stl(path):
    t = trimesh.load(path)
    t.merge_vertices()
    s = M(mf.Mesh(np.asarray(t.vertices, np.float32), np.asarray(t.faces, np.uint32)))
    assert s.status() == mf.Error.NoError and s.volume() > 0, path
    return s


def em(s, m):
    """Aplica matriz 4x4."""
    return s.transform(np.asarray(m)[:3, :4])
