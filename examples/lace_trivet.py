"""A trivet of loops, drawn without lifting the pen.

    "A trivet like lace, drawn as one line that never stops."

Every layer is one closed curve: a big circle with a smaller one turning on it. Where the line
crosses itself, the crossings hold the lace together.
"""
import numpy as np
import gcoordinator as gc

MACHINE = "Bambu Lab A1 mini 0.8 nozzle"
LAYER, LAYERS = 0.4, 12
LOOPS, TURNS = 31, 6                     # loops in all, over this many turns around the middle

t = np.linspace(0, 2 * np.pi, 6000)
x = 42 * np.cos(TURNS * t) + 30 * np.cos((TURNS - LOOPS) * t)
y = 42 * np.sin(TURNS * t) + 30 * np.sin((TURNS - LOOPS) * t)

paths = [gc.Path(x, y, np.full_like(t, (k + 1) * LAYER), layer_height=LAYER,
                 print_speed=25 if k == 0 else 50) for k in range(LAYERS)]

gcode = gc.GCode(paths, machine=MACHINE)

if __name__ == "__main__":
    gc.preview(gcode)
