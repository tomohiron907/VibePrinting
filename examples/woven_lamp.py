"""A lamp shade woven like a basket.

    "A shade for a small table light. It should look woven, so the light leaks through."

The line swings in and out as it goes around, and every round swings the other way, so each round
touches the one below only where they cross. One line from the first layer to the last, open at
both ends. For an LED light: PLA softens near a hot bulb.
"""
import numpy as np
import gcoordinator as gc

MACHINE = "Bambu Lab A1 mini 0.8 nozzle"
LAYER = 0.6
HEIGHT = 108
SWING = 2.0                 # mm, each way


def radius(z):
    """A round shade: 52 mm at the opening, 62 mm at the belly, closing in toward the top."""
    h = z / HEIGHT
    return 62 * np.sqrt(1 - ((h - 0.36) / 0.80) ** 2) - 4 * (1 - h) ** 6

paths = []
rounds = int(HEIGHT / LAYER)
WAVES = 57                  # about 6.5 mm per wave at the belly
for k in range(rounds):
    a = np.linspace(0, 2 * np.pi, WAVES * 16 + 1)
    z = np.maximum(k + a / (2 * np.pi), 1) * LAYER                    # the first round is flat
    r = radius(z)
    solid = k < 3 or k >= rounds - 4                                  # plain rings at both ends
    swing = 0 if solid else SWING * np.clip(r / 55, 0.4, 1)
    r = r + swing * np.sin((WAVES + 0.5) * a + np.pi * k)             # + 0.5: the next round is out of step
    paths.append(gc.Path(r * np.cos(a), r * np.sin(a), z, layer_height=LAYER, print_speed=30, fan_speed=100))

gcode = gc.GCode(paths, machine=MACHINE)
paths[1].layer_height = np.maximum(gcode.layer_thickness()[1], 0.05)   # the second round leaves the flat first one
gcode = gc.GCode(paths, machine=MACHINE)                               # slowly: only as much plastic as fits

if __name__ == "__main__":
    gc.preview(gcode)
