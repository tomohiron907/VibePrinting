"""A vase shaped in four sentences.

    1. "Make me a vase, about 120 mm tall."
    2. "Give it a waist."
    3. "Fold it like paper, and twist the folds."
    4. "Let the folds melt away toward the rim."

Each sentence changed a few numbers of the same script. Run it with a step to see that one:

    python -m gcoordinator view folded_vase.py        the last one
    STEP=2 python -m gcoordinator view folded_vase.py

One line per layer above the floor, rising as it goes around, so there is no seam and no travel.
"""
import os

import numpy as np
import gcoordinator as gc

STEP = int(os.environ.get("STEP", 4))

MACHINE = "Bambu Lab A1 mini 0.4 nozzle"
HEIGHT, LAYER, LINE = 120, 0.2, 0.4
FLOOR = 5                                   # solid layers
FOLDS = 12
WAIST = STEP >= 2
DEPTH = 5.0 if STEP >= 3 else 0.0           # how far the folds go in and out, mm
TWIST = np.radians(100) if STEP >= 3 else 0.0
MELT = STEP >= 4


def radius(a, z):
    """The outline: the distance from the axis at angle a and height z."""
    h = z / HEIGHT
    r = 32 + (9 * np.sin(2 * np.pi * h * 0.95 + 0.1) if WAIST else 0)
    fold = np.arcsin(0.96 * np.sin(FOLDS * (a - TWIST * h))) / 1.287     # a zigzag with soft tips
    fade = np.cos(np.pi / 2 * np.clip((h - 0.35) / 0.6, 0, 1)) ** 2 if MELT else 1
    return r + DEPTH * fold * fade


def loop(k, n=720):
    """Layer k, rising from its own height to the next layer's (flat while the floor is printed)."""
    a = np.linspace(0, 2 * np.pi, n + 1)
    z = np.full_like(a, (k + 1) * LAYER) if k < FLOOR else (k + a / (2 * np.pi)) * LAYER + LAYER
    r = radius(a, z)
    return gc.Path(r * np.cos(a), r * np.sin(a), z, extrusion_multiplier=1.2, print_speed=60)


paths, walls = [], []
for k in range(int(HEIGHT / LAYER) - 1):
    wall = loop(k)
    if k < FLOOR:
        if k == 0:
            wall.print_speed = 25
        inner = gc.Transform.offset(wall, -LINE)
        paths += [*gc.Infill.line(gc.Transform.offset(inner, -LINE * 0.9), spacing=LINE,
                                  angle=np.pi / 4 + k * np.pi / 2, print_speed=25 if k == 0 else 80), inner]
    walls.append(wall)
    paths.append(wall)

gcode = gc.GCode(paths, machine=MACHINE)
first = paths.index(walls[FLOOR])                        # the round that leaves the flat floor climbs a
walls[FLOOR].layer_height = np.clip(gcode.layer_thickness()[first], LAYER, 2 * LAYER)   # ramp: fill the gap
gcode = gc.GCode(paths, machine=MACHINE)

if __name__ == "__main__":
    gc.preview(gcode)
