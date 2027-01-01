---
name: vibe-printing
description: Design 3D prints (FDM) together with a person by writing toolpaths in Python with the gcoordinator library, checking them, and showing them in 3D and as a render before anything is printed. Use when the person wants to make something to 3D print from a description, sketch or idea (a vase, a lattice, an infill pattern, non-planar layers, a test print), or to change such a script, and no slicer or CAD file is involved.
---

# VibePrinting

You and the person design a print together. You write the code; the person decides what
it should be and whether it is ready. gcoordinator writes the G-code exactly as the code
says: there is no slicer to catch mistakes, so the checks below are the safety net.

## 0. Get the latest gcoordinator

Once per session, before anything else that uses gcoordinator, install it if it is missing and
update it if it is not the latest release. Do this yourself, without asking, in the Python
environment of the person's project, then tell them the version in one line.

First see what is there (with `uv run python` in a uv project):

```bash
python -c 'import importlib.metadata as m; d = m.distribution("gcoordinator"); print(d.version, d.read_text("direct_url.json") or "")'
```

If this prints a local folder (`"url":"file://..."`), the person works on gcoordinator itself:
leave it as it is, and do not replace it with the release. Otherwise, installed or not:

| The project | Command |
| --- | --- |
| uv (`uv.lock`, or `[tool.uv]` in `pyproject.toml`) | `uv add --upgrade-package gcoordinator gcoordinator` |
| a virtual environment | `python -m pip install -U gcoordinator` with its Python; if it has no pip, `uv pip install --python <its python> -U gcoordinator` |
| no environment | make one in the project first (`python3 -m venv .venv`), then as above |

- Use that same Python for every `python` command below (`uv run python`, `.venv/bin/python`).
- Do not install into the system Python, and never pass `--break-system-packages`.
- Run the first command again to see the version you ended up with. If the project pins an older
  one (`gcoordinator==1.1.0`), the update changes nothing: tell the person, and ask before you
  change the pin.
- If the first number of the version changed (1.x to 2.x), tell the person: their older scripts
  may need changes.
- If the update fails (no network, for one), go on with the installed version when it is 1.1 or
  later, and say that it may not be the latest.

### Ask about renders

Right after that, see whether gcoordinator can render pictures of the finished print (step 5):

```bash
python -m gcoordinator render --status
```

- Exit status 0: ready. Say nothing.
- Exit status 1, not set up: ask the person whether to install it, before you go on. This one is not
  yours to decide, unlike gcoordinator. Say what it is for (a realistic picture of each finished print),
  that it downloads Blender's Python package, bpy, once (about 400 MB, 1 GB on disk) into a separate
  Python in gcoordinator's cache directory, that their project and its Python stay as they are, and that
  the Blender application is not needed. Recommend it.
  - Yes: run `python -m gcoordinator render --setup`, in the background if you can, and go on with step 1.
  - No: the 3D view is enough. Do not ask again in this session. If they say they never want it, add a
    line that says so to the project's `CLAUDE.md`, and do not ask where you find such a line.
- Exit status 3, not possible on this computer (an Intel Mac, for one): say so in one line and go on.
- Exit status 2, or `render` is not a command: gcoordinator is older than 1.2. Go on without renders.

## 1. Agree on what to make

When starting a new print, always ask which printer and filament it is for, even when you
could guess: the person may print it on another machine this time. Offer the ones used before
in the project as choices. Turn their answer into the exact names with
`gc.list_machines(search="a1 mini")` and `gc.list_filaments(machine)`, and confirm the name
when there is more than one match (the nozzle size, for one). When changing an existing script,
keep its printer unless the person says otherwise.

Then make sure you know (ask only for what you cannot infer):

- the size, and what the print is for (decoration, a fit, a test);
- anything that must be true: a hole of a given diameter, a wall thickness, a height.

Restate the plan in one or two sentences, with the numbers, and go on.

## 2. Write the script

- Run `python -m gcoordinator guide` once per session and follow it: it is the whole API.
- Read `references/print-judgment.md` (in this skill's folder) before shaping the first print of a
  session: rules of thumb for which shapes print cleanly and which are risky (overhang steps,
  bridges, staying on the bed, small paths, strings). It is a loose guide, not a rule: prefer the
  safer shape when the person does not mind, and when they want the risky one, say why it is
  risky and what could save it.
- One script per print, in the person's project. Parameters at the top, in mm.
- Build the Paths in printing order and end with `gcode = gc.GCode(paths, machine=...)`.
  Do not save the G-code yet.
- Travels leave strings. Where they would show (the person cares how it looks, and the travels
  land on the outside or the top), wipe them: copy `scripts/wipe.py` next to the script and call
  `wipe_travels(paths)` before `gc.GCode`. Before each travel the nozzle goes back over the line
  it has just printed, then lifts, crosses and comes down. Pass `where=` to wipe only some
  travels, and `distance=` / `hop=` to tune it (defaults 5 mm and 0.4 mm). Tell the person it
  is on, since it adds travel time.

## 3. Check it yourself

```bash
python -m gcoordinator check script.py --images check/
```

- Compare the size with what was agreed.
- Read every error and warning. Fix it, or keep it only when it is intended (a designed
  bridge) and say so to the person.
- Look at the images (iso, top, front) for what the numbers miss: missing walls, infill
  outside the part, a shape that is not what was asked.
- Then run the judgment tool from this skill's folder, for what `check` does not see (steps
  against the line width, center of mass, shaking on a bed slinger, very short paths, strings):

  ```bash
  python <this skill's folder>/scripts/judge.py script.py
  ```

  Its verdicts are rough. Use them to know where to look and what to tell the person, not as
  a pass or fail; a shape it flags often prints well with more walls, a brim, slower printing
  or another orientation.

Fix and repeat until the check is clean or every remaining warning and judgment is explained.

## 4. Always show it in the browser

```bash
python -m gcoordinator view script.py
```

Every time you finish making or changing a print, run this once the check is done, without being
asked and before you tell the person it is ready. The images from `check` are for you; they do not
replace it. If warnings remain, show it anyway and explain them.

The browser is the default place to show it: `view` opens a tab, or updates the open one, even when
VS Code is running. Do not show it by running the script with `gc.preview()`: up to
gcoordinator 1.1.0 that prefers the VS Code extension. Use VS Code only when the person asks for it
(`GCOORDINATOR_PREVIEW=vscode python script.py`, with `gc.preview(gcode)` in the script).

Check that the command printed the viewer's address (`preview: http://127.0.0.1:...`) and give it to
the person, in case the tab is hidden or did not open. If it printed an error instead, fix that and
run it again. If you run on another machine than the person, that address does not work for them:
say so, show them the images from `check`, and give them the command to run on theirs.

Tell them what to look at: the size, the parts you were unsure about, and every warning you kept.
Ask what to change. Their answer is the next step: go back to 2.

When the print speed or the extrusion matters (they vary, or the person wants to tune them), tell
them the viewer's "Color" menu shows the paths colored by speed or extrusion.

When a change is about particular paths, ask the person to click them in the preview (Shift, Ctrl or
Cmd + click for more) instead of describing them, then read what they clicked:

```bash
python -m gcoordinator selection
```

It gives each path's index in the shown list (the paths given to `gc.preview()`, or the GCode's
paths), with where it is, and its speed and extrusion when a GCode is shown. Turn the indices into a condition in the script (the loop variables
that made those paths), not a list of numbers: the numbers change when the script does.

When the person points at one path and asks to change it and the ones like it ("this one and
the same kind", "all like this"), do not guess what "like it" means from one example: it fits
too many readings. Ask them to pick a few more paths that should get the change (two or three
in all is usually enough), and wait for them. Then find what those paths have in common that
the others do not, say it in a sentence with the number of paths it covers ("the third line
from the right in every layer above 5 mm: 84 paths"), and ask whether that is what they mean
before changing the script. If they say no, ask for another example rather than guessing again.

## 5. Then show what the finished print will look like

The 3D view shows the lines; a render shows the object: the same lines in plastic, under lights, made
with Blender. Do it only when it is set up (see "Ask about renders" in step 0), and always after step 4,
so that they have something to look at while it renders. If the person asks for a render and it is not
set up, offer the setup again, even if they declined before.

```bash
python -m gcoordinator render script.py -o renders/script.png --style studio --color "#2F6DB5"
```

**When the person asks for a render, ask how it should look first.** Ask everything at once, with choices
to pick from if you have a tool for that, and put your suggestion for this print first:

| Ask | Choices | Option |
| --- | --- | --- |
| Color | the filament they chose, white, one or two that suit the print, or their own | `--color "#RRGGBB"` |
| Background and light | on black, like a photograph; on a light table; as a lamp, lit from inside | `--style photo`, `studio`, `lamp` |
| Camera | a little to the right (the default), straight from the front, from above | `--azimuth -60` or `-90`; `--elevation 20`, `60` |
| Quality | normal; a quick draft; high, the slowest | `--quality normal`, `draft`, `high` |

Leave out what they have already said ("render it in blue on black" leaves the camera and the quality).
If they say it is up to you, choose, and say what you chose. For another render of the same print, keep
their answers and change only what they ask for.

**When you finish or change a print**, render it once without asking, with their last answers, or with
the filament's color and the style that suits it if they have given none. Tell them which, and that they can
change the color, background and camera. Skip it for small fixes between two versions, and for test pieces.

- It takes from half a minute to a few minutes: run it in the background if you can, say that it is on
  its way, and take the person's answer meanwhile. If they change the print before it is done, drop that
  render.
- The lines are as wide as the printer's nozzle makes them: that comes from the script's `gc.GCode`, so
  there is nothing to ask or pass.
- Dark filament shows better with `studio` than on black.
- Look at the picture yourself, then show it: in your reply if you can show images there, and by opening
  the file for them (`open` on a Mac, `start ""` on Windows, `xdg-open` on Linux); give its path too.
- Say that it is a render of the planned lines, not a promise: it shows no strings, sagging or gaps, so
  the warnings from step 3 still stand.
- If it fails, say so in one line with the reason and go on. A missing render never holds up a print.

## 6. Print only when the person says so

When they are happy, save the file they will print (`gcode.save("name.gcode")`, or
`"name.gcode.3mf"` for Bambu Lab printers) and tell them the estimated time and filament from
the report. Never send anything to a printer yourself.

## Judgment

- gcoordinator checks the nozzle tip only. For non-planar prints, steep slopes or tall
  features next to low ones, ask the person how far the nozzle sticks out below the hotend
  and fan duct, and keep the height differences around the nozzle below that.
- The first layer decides whether the print works: it must be at z = layer height, on the bed,
  with enough contact area.
- Prefer a small test print (a few layers, or a small piece) before a long one when the idea is
  new or risky. Suggest it; the person decides.
- If gcoordinator seems wrong, say so with a minimal script that shows it. Do not work around it
  silently.
