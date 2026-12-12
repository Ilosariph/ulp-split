"""KLP Lame tops on the Cherry MX ULP mount of the Chicago Steno 18x17 caps.

Bottom (ULP clip, skirt, fin) comes from the r3 cap in chicago-steno.3mf, everything above the
underside plate from the KLP Lame Choc-size STLs (stem cut off, hollow filled).

usage: python3 build.py <KLP-Lame-Keycaps checkout> <chicago-steno.3mf> <outdir>
needs trimesh, shapely, numpy, scipy, manifold3d
"""
import re, sys, zipfile, pathlib
import numpy as np, trimesh, shapely
from scipy.ndimage import median_filter
from shapely.geometry import Polygon

klp_dir, cs_3mf, out = map(pathlib.Path, sys.argv[1:4])
out.mkdir(parents=True, exist_ok=True)

CS_CUT = 1.55   # above the CS cap bottom: just above the underside plate (plate underside at +1.39)
KLP_CUT = 2.45  # KLP z whose outline matches the CS outline at CS_CUT
OVERLAP = 0.1

VARIANTS = ['Normal', 'Normal_Tilted', 'Normal_Homing', 'Thumb', 'Saddle', 'Saddle_Tilted', 'Saddle_Homing']


def cs_mesh(name):
    t = zipfile.ZipFile(cs_3mf).read(f'3D/Objects/{name}.model').decode()
    v = np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', t), float)
    f = np.array(re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', t), int)
    return trimesh.Trimesh(v, f)


def box(x0, x1, y0, y1, z0, z1):
    b = trimesh.creation.box(extents=[x1 - x0, y1 - y0, z1 - z0])
    b.apply_translation([(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2])
    return b


def cavity_fill(m, z0, step=0.05, grow=0.2):
    """Solid slabs filling the open cavity under the cap top, from z0 up to its ceiling."""
    slabs, z = [], z0
    while True:
        s = m.section([0, 0, 1], [0, 0, z])
        p, _ = s.to_2D(to_2D=np.eye(4))
        holes = [Polygon(i) for q in p.polygons_full for i in q.interiors if Polygon(i).area > 20]
        if not holes:
            break
        for h in holes:
            g = h.buffer(grow, join_style='mitre')
            slabs.append(trimesh.creation.extrude_polygon(g, 2 * step).apply_translation([0, 0, z - step]))
        z += step
    # cap the ceiling
    last = slabs[-1].copy().apply_translation([0, 0, step])
    return trimesh.boolean.union(slabs + [last], engine='manifold'), z


cs = cs_mesh('10xr3_3')
cs.apply_translation([0, 0, -cs.bounds[0, 2]])
big = 50
base = trimesh.boolean.intersection([cs, box(-big, big, -big, big, -1, CS_CUT + OVERLAP)], engine='manifold')

def klp(v):
    return trimesh.load(klp_dir / 'STL/Choc Stem + Choc Size' / f'Choc_Stem_Choc_Size_{v}.stl')


def top_heights(m, xs, ys):
    """Highest surface z per grid point (nan where nothing is hit)."""
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    o = np.c_[X.ravel(), Y.ravel(), np.full(X.size, 50.0)]
    loc, idx, _ = m.ray.intersects_location(o, np.tile([0, 0, -1.0], (len(o), 1)))
    h = np.full(len(o), np.nan)
    np.fmax.at(h, idx, loc[:, 2])
    return h.reshape(X.shape)


def heightfield_solid(xs, ys, Z, ztop):
    """Closed mesh: bottom surface Z over the grid, flat top at ztop."""
    nx, ny = len(xs), len(ys)
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    bot = np.c_[X.ravel(), Y.ravel(), Z.ravel()]
    top = bot.copy(); top[:, 2] = ztop
    v = np.vstack([bot, top]); n = nx * ny
    i = lambda a, b: a * ny + b
    f = []
    for a in range(nx - 1):
        for b in range(ny - 1):
            q = [i(a, b), i(a + 1, b), i(a + 1, b + 1), i(a, b + 1)]
            f += [[q[0], q[2], q[1]], [q[0], q[3], q[2]]]             # bottom, facing down
            f += [[q[0] + n, q[1] + n, q[2] + n], [q[0] + n, q[2] + n, q[3] + n]]
    ring = [i(a, 0) for a in range(nx)] + [i(nx - 1, b) for b in range(1, ny)] + \
           [i(a, ny - 1) for a in range(nx - 2, -1, -1)] + [i(0, b) for b in range(ny - 2, 0, -1)]
    for j in range(len(ring)):
        a, b = ring[j], ring[(j + 1) % len(ring)]
        f += [[a, b, b + n], [a, b + n, a + n]]
    m = trimesh.Trimesh(v, f)
    m.fix_normals()
    return m


def saddle_tilted(res=0.05):
    """KLP's Choc-size Saddle Tilted mesh is not closed (sliver at the front cut, in the STEP too):
    rebuild it as Normal Tilted minus everything above the Saddle Tilted top surface."""
    good, bad = klp('Normal_Tilted'), klp('Saddle_Tilted')
    xs = np.arange(-9, 9 + res / 2, res); ys = np.arange(-8.5, 8.5 + res / 2, res)
    hb, hg = top_heights(bad, xs, ys), top_heights(good, xs, ys)
    hb = median_filter(np.nan_to_num(hb, nan=-10), size=5)  # rays leaking through the crack
    cut = np.isfinite(hb) & np.isfinite(hg) & (hb < hg - 0.01)
    Z = np.where(cut, hb, 20.0)
    return trimesh.boolean.difference([good, heightfield_solid(xs, ys, Z, 30.0)], engine='manifold')


for v in VARIANTS:
    k = saddle_tilted() if v == 'Saddle_Tilted' else klp(v)
    fill, ceil = cavity_fill(k, KLP_CUT - OVERLAP - 0.05)
    top = trimesh.boolean.union([k, fill], engine='manifold')
    top = trimesh.boolean.intersection([top, box(-big, big, -big, big, KLP_CUT - OVERLAP, 50)], engine='manifold')
    top.apply_translation([0, 0, CS_CUT - KLP_CUT])
    cap = trimesh.boolean.union([base, top], engine='manifold')
    p = out / f'ULP_KLP_Lame_{v}.stl'
    cap.export(p)
    print(f'{p.name}: {cap.extents.round(2)} watertight={cap.is_watertight} ceiling={ceil:.2f} vol={cap.volume:.0f}')
