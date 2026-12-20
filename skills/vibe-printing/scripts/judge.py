"""Measure what gcoordinator's check does not: will the lines sit, will the object stay put, will it
string. Each measure comes with a rough verdict from the rules of thumb in
references/print-judgment.md.

    python judge.py script.py [--json]

Runs the script (like `python -m gcoordinator check`) and judges every gc.GCode it makes.
The verdicts are a loose guide, not a pass or fail: they point at what to look at in the images
and what to mention to the person. A shape outside them often prints well with other measures
(more walls, slower, a brim, a different orientation); none of them is a reason to refuse a shape.
"""
import json
import os
import runpy
import sys

import numpy as np

os.environ.setdefault("GCOORDINATOR_PREVIEW", "none")
import gcoordinator as gc  # noqa: E402

LEVELS = ["clean", "ugly", "fails"]

# Horizontal step to the nearest line below, in line widths (see "Each line must sit on the one below").
STEP_OK = 0.75      # up to about 55° at 0.4 mm nozzle / 0.2 mm layers
STEP_UGLY = 1.1     # up to about 65°
STEP_AIR = 2.5      # farther than this: nothing under it, printed in the air
SIDE_OK = 0.9       # a line this close to one printed before in the same layer is held sideways
BAD_LAYER = 0.3     # a layer is in trouble when this share of its line is ugly or worse
MIN_RUN = 3         # consecutive layers before a step counts: a lone layer where the shape changes does not show
SHORT_LAYER = 10.0  # mm of line in a layer below which it does not build up
SLENDER = 20.0      # height over the footprint's depth in Y above which a bed slinger shakes it
TALL = 120.0        # mm; shaking shows on a bed slinger from about 100-150 mm
SPAN_MAX = 10.0     # mm: a line between two contacts with the layer below, at most this long,
SPAN_TAUT = 2.0     # is held taut while its length over the straight distance between the
                    # contacts is at most this; above, its middle droops (ugly)


def _densify(c, step=0.2):
    """Points along a polyline, no farther apart than step."""
    if len(c) < 2:
        return c
    seg = np.diff(c, axis=0)
    n = np.maximum(1, np.ceil(np.linalg.norm(seg[:, :2], axis=1) / step)).astype(int)
    i = np.repeat(np.arange(len(seg)), n)
    f = (np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n) + 1) / np.repeat(n, n)
    return np.vstack([c[:1], c[i] + f[:, None] * seg[i]])


class _Grid:
    """Nearest-distance lookup in XY over a set of points (finds them up to 9 mm away)."""

    def __init__(self, pts, cell=3.0):
        self.cell = cell
        self.map = {}
        self.pts = pts = np.asarray(pts, float).reshape(-1, 2)
        if len(pts):
            code = self._code(np.floor(pts / cell).astype(np.int64))
            order = np.argsort(code, kind="stable")
            self.pts = pts[order]
            u, start, cnt = np.unique(code[order], return_index=True, return_counts=True)
            self.map = dict(zip(u.tolist(), zip(start.tolist(), (start + cnt).tolist())))

    @staticmethod
    def _code(k):
        return (k[:, 0] + 2**20) * 2**21 + (k[:, 1] + 2**20)

    def nearest(self, q, reach=3):
        """Distance from each query point to the nearest point, inf beyond `reach` cells.
        Looks one cell around first: a point found within one cell size is the nearest."""
        if reach <= 1:
            return self._nearest(q, reach)
        d = self._nearest(q, 1)
        far = d > self.cell
        if far.any():
            d[far] = self._nearest(q[far], reach)
        return d

    def _nearest(self, q, reach):
        d = np.full(len(q), np.inf)
        if not self.map or not len(q):
            return d
        code = self._code(np.floor(q / self.cell).astype(np.int64))
        order = np.argsort(code, kind="stable")
        u, start, cnt = np.unique(code[order], return_index=True, return_counts=True)
        offs = [i * 2**21 + j for i in range(-reach, reach + 1) for j in range(-reach, reach + 1)]
        get = self.map.get
        for c0, s0, n0 in zip(u.tolist(), start.tolist(), cnt.tolist()):
            rng = [r for r in (get(c0 + o) for o in offs) if r]
            if not rng:
                continue
            p = np.concatenate([self.pts[a:b] for a, b in rng])
            idx = order[s0:s0 + n0]
            diff = q[idx][:, None, :] - p[None]
            d[idx] = np.sqrt(np.einsum("ijk,ijk->ij", diff, diff).min(1))
        return d


def _cross2(u, v):
    """z of the cross product of 2-D vectors (np.cross no longer takes 2-D ones in NumPy 2)."""
    return u[..., 0] * v[..., 1] - u[..., 1] * v[..., 0]


def _hull(p):
    p = np.unique(np.round(p, 3), axis=0)
    if len(p) < 3:
        return p
    p = p[np.lexsort((p[:, 1], p[:, 0]))]

    def half(pts):
        h = []
        for q in pts:
            while len(h) >= 2 and _cross2(h[-1] - h[-2], q - h[-2]) <= 0:
                h.pop()
            h.append(q)
        return h

    lo, up = half(p), half(p[::-1])
    return np.array(lo[:-1] + up[:-1])


def _outside(hull, q):
    """How far q lies outside a convex polygon (0 inside)."""
    if len(hull) < 3:
        return float(np.linalg.norm(q - hull.mean(0)))
    a, b = hull, np.roll(hull, -1, axis=0)
    inside = all(_cross2(b - a, q - a) >= 0)
    if inside:
        return 0.0
    ab = b - a
    t = np.clip(((q - a) * ab).sum(1) / (ab * ab).sum(1), 0, 1)
    return float(np.min(np.linalg.norm(a + t[:, None] * ab - q, axis=1)))


def judge(gcode):
    paths = [p for p in gcode.paths]
    w = float(gcode.resolved.values.get("nozzle_diameter", 0.4))
    lh0 = float(gcode.resolved.values.get("layer_height", 0.2))
    lines = []  # per path: densified points, its layer height
    for p in paths:
        lh = gcode.path_settings(p).get("layer_height", lh0)
        lh = float(np.median(lh)) if np.ndim(lh) else float(lh)
        lines.append((_densify(np.asarray(p.coords, float)), lh, p))
    allz = np.concatenate([c[:, 2] for c, _, _ in lines])
    zmin, zmax = allz.min(), allz.max()
    first = [c for c, lh, _ in lines if np.median(c[:, 2]) <= zmin + 0.5 * lh]

    # 1. Steps: each point against the material under it, printed before it.
    zmed = np.array([float(np.median(c[:, 2])) for c, _, _ in lines])
    lo = np.array([c[:, :2].min(0) for c, _, _ in lines]).reshape(-1, 2)
    hi = np.array([c[:, :2].max(0) for c, _, _ in lines]).reshape(-1, 2)
    cls = []        # per path: share of points ok / ugly / fails / air, and its z
    spans = []      # short spans: length over the distance between contacts
    grids = {}      # the layer below's grid, built once per set of paths
    for i, (c, lh, _) in enumerate(lines):
        z = zmed[i]
        if z <= zmin + 0.5 * lh:
            continue
        # the layer below: the highest one printed before, under this one
        zb = zmed[:i]
        under = zb < z - 0.3 * lh
        if under.any():
            sel = np.flatnonzero(np.abs(zb - zb[under].max()) < 0.3 * lh)
            key = sel.tobytes()
            if key not in grids:
                grids = {key: _Grid(np.vstack([lines[j][0][:, :2] for j in sel]))}
            r = grids[key].nearest(c[:, :2]) / w
        else:
            r = np.full(len(c), np.inf)
        # held sideways by a line printed before in the same layer (only where it matters)
        need = r > STEP_OK
        if need.any():
            q = c[need, :2]
            near = ((np.abs(zb - z) < 0.4 * lh) & np.all(lo[:i] <= q.max(0) + 1, axis=1)
                    & np.all(hi[:i] >= q.min(0) - 1, axis=1))
            if near.any():
                g = _Grid(np.vstack([lines[j][0][:, :2] for j in np.flatnonzero(near)]))
                side = g.nearest(q, 1) / w
                r[need] = np.where(side <= SIDE_OK, np.minimum(r[need], STEP_OK), r[need])
        r = _taut_spans(c, r * w, w, spans) / w
        cls.append((z, np.mean(r <= STEP_OK), np.mean((r > STEP_OK) & (r <= STEP_UGLY)),
                    np.mean((r > STEP_UGLY) & (r <= STEP_AIR)), np.mean(r > STEP_AIR), len(c)))

    out = {"line_width": w, "height": round(float(zmax), 2), "measures": {}}
    m = out["measures"]

    if cls:
        a = np.array(cls)
        by_layer = {}
        for z, ok, ug, fa, air, n in a:
            k = round(z, 2)
            by_layer.setdefault(k, np.zeros(5))
            by_layer[k] += np.array([ok * n, ug * n, fa * n, air * n, n])
        zs = np.array(sorted(by_layer))
        v = np.array([by_layer[k] for k in zs])
        share = v[:, :4] / v[:, 4:5]
        # a lone steep layer (where the shape changes) does not show: count runs of MIN_RUN layers
        fail_layers = zs[_runs(share[:, 2] > BAD_LAYER)]
        ugly_layers = zs[_runs((share[:, 1] + share[:, 2]) > BAD_LAYER)]
        air_layers = zs[_runs(share[:, 3] > BAD_LAYER)]
        gap = 1.6 * float(np.median(np.diff(zs))) if len(zs) > 1 else 0.65
        verdict = "fails" if len(fail_layers) else "ugly" if len(ugly_layers) else "clean"
        m["steps"] = {
            "verdict": verdict,
            "share_of_line": {k: round(float(x), 3) for k, x in
                              zip(["sits", "steep", "too_steep", "in_air"], v[:, :4].sum(0) / v[:, 4].sum())},
            "layers_too_steep": _ranges(fail_layers, gap),
            "layers_steep": _ranges(np.setdiff1d(ugly_layers, fail_layers), gap),
            "layers_in_air": _ranges(air_layers, gap),
            "note": "in_air: nothing under it within 2.5 line widths: a bridge, or lines falling. "
                    "Bridges need both ends firmly attached.",
        }

    # 2. Stability: center of mass of what is printed so far, against the first layer's hull.
    if first:
        hull = _hull(np.vstack(first)[:, :2])
        base = max(1e-6, float(np.sqrt(_area(hull) / np.pi)))
        mass, mom, worst, worst_z = 0.0, np.zeros(2), 0.0, None
        for c, lh, _ in lines:
            seg = np.linalg.norm(np.diff(c[:, :2], axis=0), axis=1)
            mid = (c[1:, :2] + c[:-1, :2]) / 2
            mass += seg.sum() * lh
            mom += (mid * seg[:, None]).sum(0) * lh
            if mass > 0:
                d = _outside(hull, mom / mass)
                if d > worst:
                    worst, worst_z = d, float(np.median(c[:, 2]))
        rel = worst / base
        m["stability"] = {
            "verdict": "fails" if rel > 0.25 else "clean",
            "advice": "add a brim" if 0 < rel <= 0.25 else None,
            "center_of_mass_outside_base_mm": round(worst, 2),
            "at_height": worst_z,
            "base_radius_mm": round(base, 2),
            "note": "outside the base: it tips and comes off the bed. Slightly outside: add a brim.",
        }

    # 3. Shaking on a bed slinger (moves in Y).
    if first:
        f = np.vstack(first)
        depth_y = float(np.ptp(f[:, 1])) or w
        ratio = float(zmax) / depth_y
        m["shaking"] = {
            "verdict": "ugly" if ratio > SLENDER or zmax > TALL else "clean",
            "height_over_y_depth": round(ratio, 1),
            "note": "A1 mini and other bed slingers move the object in Y: thin in Y and tall shakes; "
                    "turn it so its long side runs along Y.",
        }

    # 4. Small layers: too little line per layer to build on.
    per_layer = {}
    for c, lh, _ in lines:
        k = round(float(np.median(c[:, 2])), 2)
        per_layer[k] = per_layer.get(k, 0) + float(np.linalg.norm(np.diff(c[:, :2], axis=0), axis=1).sum())
    small = np.array(sorted(k for k, L in per_layer.items() if L < SHORT_LAYER))
    share_small = len(small) / max(1, len(per_layer))
    m["small_layers"] = {
        "verdict": "fails" if share_small > 0.5 else "ugly" if len(small) else "clean",
        "layers": _ranges(small),
        "share": round(share_small, 3),
        "note": f"layers with less than {SHORT_LAYER:.0f} mm of line: the tip of a cone is ugly; "
                "stacking such layers all the way does not build up.",
    }

    # 5. Strings: travels and open path ends per layer.
    n_layers = max(1, len(per_layer))
    travels = 0
    wiped = 0
    ends = 0
    for (c, lh, p), (c2, _, _) in zip(lines[:-1], lines[1:]):
        if np.linalg.norm(c[-1, :2] - c2[0, :2]) > 1.0:
            travels += 1
            wiped += p.travel_path is not None
    for c, lh, p in lines:
        if np.linalg.norm(c[0] - c[-1]) > 0.5:
            ends += 2
    t_per = travels / n_layers
    m["strings"] = {
        "verdict": "clean",
        "advice": "travels in most layers: see whether the strings land where they show; if they do, "
                  "make it one stroke or wipe them (scripts/wipe.py)"
                  if (travels - wiped) / n_layers >= 0.9 else None,
        "travels_per_layer": round(t_per, 2),
        "wiped_travels_per_layer": round(wiped / n_layers, 2),
        "open_path_ends_per_layer": round(ends / n_layers, 2),
        "note": "every travel can leave a string; it is ugly only where it shows (judge that). "
                "One continuous stroke per layer avoids them.",
    }

    out["verdict"] = max((x["verdict"] for x in m.values()), key=LEVELS.index)
    return out


def _taut_spans(c, d, w, spans):
    """A run of points off the line below, with contacts at both ends and short, is held taut
    between them (a wave that touches the layer below now and then): count it as sitting, or as steep when it is too curved and droops.
    Appends each such run's length over the distance between its contacts to `spans`."""
    d = d.copy()
    sits = d <= STEP_OK * w
    seg = np.r_[0, np.linalg.norm(np.diff(c[:, :2], axis=0), axis=1)]
    s = np.cumsum(seg)
    i, n = 0, len(d)
    while i < n:
        if sits[i]:
            i += 1
            continue
        j = i
        while j < n and not sits[j]:
            j += 1
        if i > 0 and j < n:  # contacts at both ends
            length = s[j] - s[i - 1]
            base = max(float(np.linalg.norm(c[j, :2] - c[i - 1, :2])), 1e-6)
            if length <= SPAN_MAX and np.all(np.isfinite(d[i:j])):
                spans.append(length / base)
                d[i:j] = 0 if length / base <= SPAN_TAUT else (STEP_OK + STEP_UGLY) / 2 * w
        i = j
    return d


def _area(h):
    if len(h) < 3:
        return 0.0
    x, y = h[:, 0], h[:, 1]
    return 0.5 * abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))


def _runs(mask, n=None):
    """mask with only the runs of at least n consecutive True kept."""
    n = MIN_RUN if n is None else n
    mask = np.asarray(mask, bool)
    out = np.zeros_like(mask)
    i = 0
    while i < len(mask):
        if mask[i]:
            j = i
            while j < len(mask) and mask[j]:
                j += 1
            if j - i >= n:
                out[i:j] = True
            i = j
        else:
            i += 1
    return out


def _ranges(zs, gap=0.65):
    """[[z_from, z_to], ...] of runs of layers."""
    zs = np.sort(np.asarray(zs, float))
    if not len(zs):
        return []
    out, start, prev = [], zs[0], zs[0]
    for z in zs[1:]:
        if z - prev > gap:
            out.append([round(start, 2), round(prev, 2)])
            start = z
        prev = z
    out.append([round(start, 2), round(prev, 2)])
    return out


def run_script(script):
    made = []
    base = gc.GCode

    class Recording(base):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            made.append(self)

    gc.GCode = Recording
    try:
        runpy.run_path(script, run_name="__main__")
    finally:
        gc.GCode = base
    return made


def _text(r):
    lines = [f"rough verdict: {r['verdict']}   (height {r['height']} mm, line width {r['line_width']} mm)"]
    for name, x in r["measures"].items():
        rest = {k: v for k, v in x.items() if k not in ("verdict", "note")}
        lines.append(f"  {name:13s} {x['verdict']:6s} {json.dumps(rest, ensure_ascii=False)}")
        lines.append(f"  {'':13s}        {x['note']}")
    return "\n".join(lines)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        sys.exit(__doc__)
    results = [judge(g) for g in run_script(args[0])]
    if "--json" in sys.argv:
        print(json.dumps(results, ensure_ascii=False, indent=1))
    else:
        for i, r in enumerate(results, 1):
            print(f"GCode {i}: " + _text(r))
