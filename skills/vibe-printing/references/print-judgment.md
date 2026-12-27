# Shapes that print well, and shapes to be careful with

<!-- Written from interviews with the author and the author's judgments of test cases. -->

Baseline: Bambu Lab printers, mostly the A1 mini (a bed slinger: the bed moves in Y) with PLA.
Judgments below are for that unless noted.

These are rules of thumb from one person's experience: a loose guide to keep in mind while
shaping a print, not a test to pass. Use them to choose the safer shape when the person does not
care, and to tell the person what is risky and why when they do. A shape outside them often
prints well with another measure (more walls, slower, more fan, a brim, a different
orientation): suggest that, or a test print, rather than refusing the shape. The numbers are
rough and will not match every machine, filament or setting.

## The way to think

A 3D printer does not print a solid. It places molten plastic, a fluid, where it should go.
Think as the plastic coming out of the nozzle. For each line, ask:

- What is under it? Does it sit on the line below, or hang in the air?
- What does it stick to at its ends and along its side?
- What pulls on it as it cools and shrinks, and do those pulls cancel?
- Does the whole object stay put on the bed while the bed moves?

Seen that way, things a slicer would never do become possible (a ledge built sideways, lines in
the air), and problems have fluid answers (see stringing).

## Outcomes

Tendencies, not grades:

- Clean: prints well.
- Ugly but works: prints, with visible flaws. The flaw that matters most is stringing from travels.
- Fails: does not build up, or comes off the bed.

## Each line must sit on the one below

The horizontal step between a line and the line under it decides whether it sits or sags.

- Single wall, 0.4 mm nozzle, 0.2 mm layers, by angle from vertical: up to 45° clean (a step
  of 0.2 mm); around 55–60° grey, ugly but often works (0.3–0.35 mm); 70° and beyond fails
  (0.55 mm and more).
- A wider line holds more: with a 0.8 mm nozzle and 0.2 mm layers, about 55° still works.
  (Derived, to confirm: clean while the step stays under about half the line width.)
- Two or three walls hold more than a single wall: the extra walls support each other.
- Watch the bottom of round shapes. A sphere, or a cylinder lying on its side, starts on the
  bed with lines that are almost horizontal: the second layer does not sit on the first, and
  the print fails. If it must be printed that way, give the lowest layers more walls, fewer
  as it rises (5 on the first layer, 4 on the second, ...), so each layer has something to
  sit on.
- Watch the top of closing shapes: a dome that closes to a point fails near the top.
- Flip the object when that removes the overhang (a bowl that widens upward prints better
  upside down, if the function allows).

Sideways growth, an exception: a horizontal ledge can be built out from a wall with concentric
lines spaced closer than the line width (0.3–0.35 mm for a 0.4 mm nozzle): each line sticks to
its neighbour, not to anything below. This works for a round ledge, where the shrinkage is
even; a square ledge fails, because the shrinkage gathers at the corners.

## Shrinkage, symmetry, uniformity

- Every line shrinks as it cools and pulls on what it is attached to. Where the pulls are even
  (round, symmetric shapes), it prints clean; where they gather in one place (corners of a
  square ledge, a lopsided overhang), it distorts.
- A sharp corner that only stacks vertically (no overhang) prints fine, even on a lopsided
  shape like a teardrop. A sharp corner that also overhangs is hard (even 60°), and harder
  when the shape is not symmetric.
- Uniform flaws read as design: the eye accepts a shape whose every part deviates the same way
  (a square column twisted 360°, its corners overhanging all alike). What looks bad is a place
  that breaks locally.

## Bridges and lines in the air

- About 30 mm prints fine at normal speed. Longer (50 mm has worked): slower, with strong fan
  cooling, so the line is pulled taut and sets before it sags. gcoordinator warns above
  `max_bridge` (10 mm by default): a designed bridge is fine.
- What matters most is that both ends of the bridge stick firmly. A single wall is often not
  enough for that: give the walls the bridge lands on more lines (about 4), at least near the
  bridge.

## Stability on the bed

- Find the center of mass of the whole object and see whether it lies over the contact area.
  If it lies outside (a column spiralling outward, a cylinder leaning 50°), the object comes
  off the bed: fails. Leaning 30° over a small base can work; add a brim.
- An object with a small base whose center of mass is above that base (a bowl opening from a
  small foot) is fine; a brim makes it safer.
- Brim: about 5 loops around the base on the first layer.
- The A1 mini moves the bed, and so the object, in Y. The shaking shows from about
  100–150 mm of height. A thin plate along X shakes already at 60 mm and its top gets rough;
  the same plate along Y (face parallel to Y, moving edgewise) is fine. Orient thin and tall
  objects with that in mind.

## Too much plastic in one place

- A line printed over a line already there, in the same layer, has no room: the plastic is
  pushed out to the sides and up, the surface turns lumpy and the nozzle drags through it.
  The same happens where lines are packed much closer than the line width.
- Lines that cross are fine, and make the part stronger: they overlap only at the crossing.
  What to avoid is lines lying along each other, fully overlapping (a path that goes back over
  itself while extruding, two paths drawn on the same track, parallel lines far closer than
  the line width).
- Neighbouring lines about a line width apart is normal. Slightly closer is fine and sometimes
  wanted (the sideways ledge above, 0.3–0.35 mm at a 0.4 mm nozzle).
- Moving over a printed line without extruding (a wipe, see stringing) adds nothing: it is fine.

## Small paths

- Each layer's path must be long enough to build on. Stacking very short paths (a few mm of
  line per layer, such as the legs of a thin single-wall arch) does not build up at all.
- A small layer, such as the tip of a cone: fine down to the last few mm, ugly at a radius of
  about 0.5 mm.
- Many thin pillars (about 3 mm) are a shape to avoid, though they print: each is a short loop
  with a travel between, and the pressure in the nozzle never settles. A single tube of 6 mm is fine.
- Several separate islands in a layer mean a travel between them in every layer, and strings:
  add z hop or similar, and a brim.

## Stringing and path ends

- Each travel can leave a string. What matters is whether it lands where it is seen: the top,
  the outside, the outline of a model without walls. Inside a closed object, or behind a wall,
  it does not show.
- Design the visible parts as one continuous stroke as far as possible. An open path (an L-shaped
  wall) has ends, and so strings, every layer.
- Where many paths start and end at an edge (infill or a lattice without a wall around it),
  the ends gather there, exposed: it prints, but that edge is ugly.
- When a travel cannot be avoided and must not string: travel back along the path just
  printed, without extruding, for some distance before leaving. The string is absorbed into
  the printed line. `scripts/wipe.py` builds these travels (see SKILL.md). It only costs
  travel time: on a print where looks matter, wiping every travel is fine; limit it to the
  travels that show when the time adds up.
- The pressure in the nozzle lags the G-code: at the start of a line the plastic comes out a
  few tenths of a mm late, at the end a little too much comes out. Even with the trick above,
  the next start lags. How much depends on the temperature and the printer: a picture to keep
  in mind, not a number.

## Seams and spirals

Seams usually do not matter; put them at corners. A spiral (z rising continuously, no seam)
prints clean for certain, and is the way to print woven structures without breaking the pattern.

## Skirt and first layer

- Print a skirt by default: one loop around the object on the first layer, the outline of its
  base offset outward by about 10 mm. It brings the pressure in the nozzle to a steady state
  before the object starts, so the object's first line comes out right.
- First layer: nothing special, somewhat slower.

## Woven structures

A special technique that few people use; the numbers here come from a handful of prints and are
the roughest in this guide. A wall whose wave flips phase every layer. How it comes out depends on the nozzle, the
extrusion and the speed: confirm with a test print. Usually printed with a 0.8 mm nozzle
(a 0.4 mm nozzle rarely gives a clean weave), amplitude about 2–3 mm, sometimes 4.

- Each half wave should look roughly like an equilateral triangle, not a tall spike or a flat
  bump. As a number, 4A/λ (half-wave height over its base; equilateral is about 0.87).
- Clean: 0.4 mm nozzle, A 0.8, λ 3.9 (0.82); 0.8 mm nozzle, 0.6 mm layers, A 2, λ 6.3 (1.27);
  example wave_cylinder, A 2, λ 6.2, 0.7 mm layers (1.3).
- Too large: A 2.5, λ 3.9 (2.56); A 4, λ 6.3 (2.54). With the phase flipping, the peak of layer
  N lies over layer N-2, not N-1: a small amplitude lets the line shrink taut across, a large
  one lets the peak drop.
- Too small: A 1.0, λ 12.1 (0.33): prints, but reads as a textured cylinder, not a weave.
- Exceptions are common: example wave_bottle, A 3, λ 5.4, 1.0 mm layers (2.2), printed clean.

## Non-planar layers

No experience yet; it depends on the machine (how far the nozzle sticks out below the hotend
and fan duct). Suggest a test print.

## What gcoordinator's check does not see

`check` warns about lines in the air and wrong layer thickness. It does not see: the step
against the line width, the center of mass against the contact area, the height and orientation
on a bed slinger, very short paths, lines overlapping in the same layer, path ends on visible edges, or the balance of a weave. Judge
those from the path.

## Not important (to the author)

- Print speed, in general.
