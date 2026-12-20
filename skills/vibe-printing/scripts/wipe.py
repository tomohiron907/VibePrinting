"""Hide the strings of travels: before leaving a Path, the nozzle goes back over the line it has
just printed, without extruding, so the ooze is wiped into that line instead of being pulled
across the gap. See "Stringing and path ends" in references/print-judgment.md.

Copy this file next to the person's script and use it there:

    from wipe import wipe_travels

    ...build paths in printing order...
    wipe_travels(paths)                                  # every travel
    wipe_travels(paths, where=lambda p, nxt: p in outer_walls)   # only after these Paths

It sets `travel_path` on the Paths (a gc.Travel) and returns how many travels it changed.
The route after a Path:

1. over the Path just printed for at least `distance` mm: back along it, or for a closed loop
   on past its end over its beginning, whichever ends nearer the next start; and on along it to the point nearest the next Path's start, so the open
   jump that remains is as short as possible;
2. up by `hop` mm, across, and down onto the next start (gcoordinator adds no z hop of its own
   on a travel_path). No lift when the jump left is shorter than `min_jump`.

Retraction, when it is on, still happens at the end of the Path, before the wipe. The wipe
runs at the travel speed; set `travel_speed` on the Path to change it.
Travels shorter than `min_travel` and Paths that already have a travel_path are left alone.
"""
import numpy as np

import gcoordinator as gc


def _flatten(paths):
    if isinstance(paths, gc.Path):
        return [paths]
    out = []
    for p in paths:
        out += _flatten(p)
    return out


def _route(c, end_s, start_s, closed, L):
    """Points along the polyline c (arc length s) from end_s to start_s, the short way for a closed one."""
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])

    def at(v):
        return np.array([np.interp(v, s, c[:, k]) for k in range(3)])

    if not closed:
        inner = s[(s < end_s) & (s > start_s)][::-1]
        return np.vstack([at(v) for v in inner] + [at(start_s)])
    fwd = (start_s - end_s) % L          # going on past the end, i.e. from the start again
    back = (end_s - start_s) % L
    pts = []
    if back <= fwd:
        if start_s <= end_s:
            inner = s[(s < end_s) & (s > start_s)][::-1]
        else:
            inner = np.concatenate([s[s < end_s][::-1], s[s > start_s][::-1]])
    else:
        if start_s >= end_s:
            inner = s[(s > end_s) & (s < start_s)]
        else:
            inner = np.concatenate([s[s > end_s], s[s < start_s]])
    pts = [at(v) for v in inner] + [at(start_s)]
    return np.vstack(pts)


def wipe_travel(path, next_path, distance=5.0, hop=0.4, min_jump=1.0, step=0.5):
    """The gc.Travel for the travel from path to next_path (see the module's docstring)."""
    c = np.asarray(path.coords, float)
    seg = np.linalg.norm(np.diff(c, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    L = float(s[-1])
    if L <= 0:
        return None
    closed = np.linalg.norm(c[0] - c[-1]) < 0.05
    target = np.asarray(next_path.coords[0], float)

    # Candidate points along the path, and how far the nozzle goes over the printed line to reach each.
    cand = np.linspace(0, L, max(2, int(np.ceil(L / step)) + 1))
    walk = (L - cand) if not closed else np.minimum(L - cand, cand)   # closed: end = start, both ways
    need = min(distance, L if not closed else L / 2)
    ok = walk >= need - 1e-9
    xy = np.column_stack([np.interp(cand, s, c[:, 0]), np.interp(cand, s, c[:, 1])])
    gap = np.hypot(*(xy - target[:2]).T)
    cost = np.where(ok, gap + 1e-3 * walk, np.inf)       # shortest jump; then the shortest wipe
    stop = cand[int(np.argmin(cost))]

    pts = _route(c, L, stop, closed, L)
    end = pts[-1]
    jump = float(np.hypot(*(end[:2] - target[:2])))
    if hop and jump >= min_jump:
        zt = max(end[2], target[2]) + hop
        pts = np.vstack([pts, [end[0], end[1], zt], [target[0], target[1], zt]])
    return gc.Travel(pts[:, 0], pts[:, 1], pts[:, 2])


def wipe_travels(paths, distance=5.0, hop=0.4, min_jump=1.0, min_travel=1.0, where=None):
    """Set a wiping travel_path on every Path (in printing order) whose travel to the next is at
    least min_travel mm and for which where(path, next_path) is true (default: all).
    Returns the number of travels changed."""
    flat = _flatten(paths)
    n = 0
    for p, nxt in zip(flat[:-1], flat[1:]):
        if p.travel_path is not None:
            continue
        if np.hypot(*(np.asarray(p.end)[:2] - np.asarray(nxt.start)[:2])) < min_travel:
            continue
        if where is not None and not where(p, nxt):
            continue
        t = wipe_travel(p, nxt, distance=distance, hop=hop, min_jump=min_jump)
        if t is not None:
            p.travel_path = t
            n += 1
    return n
