"""A desk tray like a raked zen garden.

    "A little tray for my desk that looks like a zen garden: sand raked around three stones."

The rake marks are the print lines. They follow the streamlines of water flowing past three round
pillars, so they part before each stone and close again behind it.
"""
import contourpy
import numpy as np
import gcoordinator as gc

MACHINE = "Bambu Lab A1 mini 0.4 nozzle"
LAYER, LINE = 0.2, 0.4
W, D, CORNER = 150, 96, 14                               # mm
FLOOR, MARKS, WALL = 5, 4, 40                            # layers: the floor, the rake marks, the rim
RAKE = 2.0                                               # mm between the marks
STONES = [(-34, 13, 13.0, 9.0), (27, -17, 17.0, 12.5), (45, 21, 8.0, 5.5)]    # x, y, radius, height


def rounded(w, d, r, z):
    q = np.linspace(0, np.pi / 2, 24)
    x = np.concatenate([sx * (w / 2 - r) + r * np.cos(q + o) for sx, o in
                        ((1, 0), (-1, np.pi / 2), (-1, np.pi), (1, 3 * np.pi / 2))])
    y = np.concatenate([sy * (d / 2 - r) + r * np.sin(q + o) for sy, o in
                        ((1, 0), (1, np.pi / 2), (-1, np.pi), (-1, 3 * np.pi / 2))])
    return gc.Path(np.append(x, x[0]), np.append(y, y[0]), np.full(x.size + 1, z))


def circle(x, y, r, z):
    t = np.linspace(0, 2 * np.pi, 90)
    return gc.Path(x + r * np.cos(t), y + r * np.sin(t), np.full_like(t, z))


def rake_marks():
    """The streamlines inside the rim and outside the stones, as arrays of points."""
    X, Y = np.meshgrid(np.arange(-W / 2, W / 2 + 0.1, 0.25), np.arange(-D / 2, D / 2 + 0.1, 0.25))
    flow = Y + 1.5 * np.sin(X / 24)
    for x, y, r, _ in STONES:
        flow = flow - (Y - y) * (r + 1.2) ** 2 / np.maximum((X - x) ** 2 + (Y - y) ** 2, 1)
    keep = np.maximum(np.abs(X) - (W / 2 - CORNER), 0) ** 2 + np.maximum(np.abs(Y) - (D / 2 - CORNER), 0) ** 2 \
        < (CORNER - 1.8) ** 2
    for x, y, r, _ in STONES:
        keep &= np.hypot(X - x, Y - y) > r + 0.8
    lines = contourpy.contour_generator(X, Y, np.ma.array(flow, mask=~keep))
    found = [c[::3] for level in np.arange(-D, D, RAKE) for c in lines.lines(level)]
    return [c for c in found if np.linalg.norm(np.diff(c, axis=0), axis=1).sum() > 4]


paths = []
marks = rake_marks()
top = FLOOR * LAYER
for k in range(WALL):
    z = (k + 1) * LAYER
    rim = [rounded(W - 2 * i * LINE, D - 2 * i * LINE, CORNER - i * LINE, z) for i in range(3)]
    paths += rim
    if k < FLOOR:
        paths.append(gc.Infill.line(gc.Transform.offset(rim[-1], -LINE * 0.9), spacing=LINE,
                                    angle=np.pi / 4 + k * np.pi / 2, print_speed=30 if k == 0 else 90))
    elif k < FLOOR + MARKS:
        paths.append(gc.sort_paths([gc.Path(c[:, 0], c[:, 1], np.full(len(c), z), print_speed=60)
                                    for c in marks], allow_reverse=True))
for x, y, r, height in STONES:                            # one stone at a time, a solid dome of rings
    for k in range(FLOOR, int((top + height) / LAYER)):
        h = ((k + 0.5) * LAYER - top) / height
        edge = r * (1 - h ** 2.6) ** 0.5
        paths += [circle(x, y, s, (k + 1) * LAYER) for s in np.arange(edge, 0.3, -LINE)]

gcode = gc.GCode(paths, machine=MACHINE)

if __name__ == "__main__":
    gc.preview(gcode)
