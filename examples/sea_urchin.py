"""An LED tea-light holder like a sea urchin's shell.

    "A holder for an LED tea light, like the shell of a sea urchin, with rows of little bumps."

Ten petals, and on each of them rows of bumps, largest in the middle.
"""
import numpy as np
import gcoordinator as gc

MACHINE = "Bambu Lab A1 mini 0.4 nozzle"
LAYER, LINE = 0.2, 0.4
HEIGHT = 58                              # mm
FLOOR = 5
PETALS, ROWS, COLUMNS = 10, 14, 60


def radius(a, z):
    h = z / HEIGHT
    body = 24 + 21 * np.sin(np.pi * (0.10 + 0.80 * h)) ** 0.9
    petal = np.abs(np.cos(PETALS / 2 * a))                        # 1 in the middle of a petal, 0 between two
    up = np.sin(np.pi * ROWS * h) ** 2
    around = np.cos(COLUMNS / 2 * a) ** 2
    size = 1.7 * (0.25 + 0.75 * petal) * np.sin(np.pi * np.clip(0.04 + 0.9 * h, 0, 1)) ** 0.8
    return body + 2.2 * np.sqrt(petal + 0.02) + size * up * around


paths = []
a = np.linspace(0, 2 * np.pi, 1201)
for k in range(int(HEIGHT / LAYER)):
    z = (k + 1) * LAYER
    r = radius(a, z)
    outer = gc.Path(r * np.cos(a), r * np.sin(a), np.full_like(a, z), print_speed=25 if k == 0 else 50)
    s = r - LINE
    inner = gc.Path(s * np.cos(a), s * np.sin(a), np.full_like(a, z), print_speed=25 if k == 0 else 60)
    if k < FLOOR:
        paths.append(gc.Infill.line(gc.Transform.offset(inner, -LINE * 0.9), spacing=LINE,
                                    angle=np.pi / 4 + k * np.pi / 2, print_speed=25 if k == 0 else 90))
    paths += [inner, outer]

gcode = gc.GCode(paths, machine=MACHINE)

if __name__ == "__main__":
    gc.preview(gcode)
