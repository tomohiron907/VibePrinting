# VibePrinting

**Say what you want to hold. Watch it take shape. Print it.**

VibePrinting is a [Claude Code](https://claude.com/claude-code) skill for designing 3D prints by talking.
No CAD, no slicer: the agent writes the path of the nozzle itself, so a sentence is enough to begin with, and
the next sentence is enough to change it.

<table>
<tr>
<td width="25%"><img src="images/vase-1.jpg" alt="A plain cylinder"></td>
<td width="25%"><img src="images/vase-2.jpg" alt="The cylinder has become a vase with a round belly and a narrow neck"></td>
<td width="25%"><img src="images/vase-3.jpg" alt="The vase now has deep, sharp folds that twist around it"></td>
<td width="25%"><img src="images/vase-4.jpg" alt="The folds fade into a smooth round rim"></td>
</tr>
<tr>
<td align="center"><i>“Make me a vase, about 120 mm tall.”</i></td>
<td align="center"><i>“Give it a waist.”</i></td>
<td align="center"><i>“Fold it like paper, and twist the folds.”</i></td>
<td align="center"><i>“Let the folds melt away toward the rim.”</i></td>
</tr>
</table>

Four sentences, one script ([folded_vase.py](examples/folded_vase.py)). The last vase prints in about an hour
with 23 g of PLA, in one line that climbs from the floor to the rim without a seam.

## What would you ask for?

<table>
<tr>
<td width="50%"><img src="images/woven-lamp.jpg" alt="A round lamp shade with a woven wall, glowing from inside"></td>
<td width="50%"><img src="images/zen-garden.jpg" alt="A tray with raked lines flowing around three round stones"></td>
</tr>
<tr>
<td valign="top"><i>“A shade for a small table light. It should look woven, so the light leaks through.”</i><br><a href="examples/woven_lamp.py">woven_lamp.py</a></td>
<td valign="top"><i>“A little tray for my desk that looks like a zen garden: sand raked around three stones.”</i><br><a href="examples/zen_garden.py">zen_garden.py</a></td>
</tr>
<tr>
<td><img src="images/sea-urchin.jpg" alt="A round vessel with ten petals covered in rows of small bumps"></td>
<td><img src="images/lace-trivet.jpg" alt="A round trivet made of overlapping loops"></td>
</tr>
<tr>
<td valign="top"><i>“A holder for an LED tea light, like the shell of a sea urchin, with rows of little bumps.”</i><br><a href="examples/sea_urchin.py">sea_urchin.py</a></td>
<td valign="top"><i>“A trivet like lace, drawn as one line that never stops.”</i><br><a href="examples/lace_trivet.py">lace_trivet.py</a></td>
</tr>
</table>

### In plastic

![Photograph of five printed vessels with woven and rippled walls](images/printed.jpg)

These are photographs of prints made the same way, with
[gcoordinator](https://github.com/tomohiron907/gcoordinator), the Python library the agent writes in.
Woven walls, ribs and open lattices come from placing each line on purpose. That is what you are asking the
agent to do.

Some first sentences to steal:

- *“A pen stand that looks like it was knitted.”*
- *“A bowl whose rim moves like the edge of a jellyfish.”*
- *“A night light that throws a flower on the wall.”*
- *“A coaster of the hills behind my house.”*
- *“A planter with ribs like a cactus, for a cactus.”*

## Start

You need [Claude Code](https://claude.com/claude-code) and Python 3.10 or later. In Claude Code:

```
/plugin marketplace add tomohiron907/VibePrinting
/plugin install vibe-printing@vibe-printing
```

Then open Claude Code in an empty folder and say what you want to make. The skill installs gcoordinator for you and
keeps it at the latest release. It also asks whether you want renders, realistic pictures of the finished print,
which need a larger download.

## How a session goes

1. **You describe it.** The agent asks which printer and filament you have, and repeats the plan in a sentence or
   two, with the numbers.
2. **It draws the path and checks it.** Size, time, filament, lines hanging in the air, steps too steep to hold,
   strings, balance on the bed: the agent looks for trouble and fixes it, or tells you what is risky and why.
3. **You see it in 3D.** Every version opens in your browser. Turn it around and go through it layer by layer.
4. **You see it finished.** If you said yes to renders, you also get a picture of the print. Say *“render it”*, and
   the agent asks for the color, the background and the camera.
5. **You point, and talk.** Click a line in the viewer and say *“make the ones like this thicker”*.
6. **You decide when to print.** Only then does the agent save the file, for your printer. It never sends anything
   to a printer itself.

![The vase in the browser viewer](images/viewer.jpg)

## What is inside

```
skills/vibe-printing/SKILL.md                      the steps the agent follows
skills/vibe-printing/references/print-judgment.md  what prints well and what is risky, from experience
skills/vibe-printing/scripts/judge.py              checks a print against those rules of thumb
skills/vibe-printing/scripts/wipe.py               wipes the nozzle before travels, to hide strings
examples/                                          the prints on this page
```

gcoordinator gives the facts: the G-code, the report, the images, the viewer. This skill gives the steps and the
judgment.

<details>
<summary>Updating, other ways to install, and options</summary>

**Update the skill:** `/plugin marketplace update vibe-printing`

**Use it without installing the plugin:** clone the repository and load it, or copy the skill's folder:

```bash
git clone https://github.com/tomohiron907/VibePrinting.git
claude --plugin-dir ./VibePrinting
# or
cp -r VibePrinting/skills/vibe-printing ~/.claude/skills/
```

**Install gcoordinator by hand:** `uv add gcoordinator`, or `pip install -U gcoordinator`. If your project uses a
local, editable copy of gcoordinator, the agent leaves it as it is.

**Pictures of the finished print:** they are made with Blender's Python package (bpy), which the agent installs only
if you agree: about 400 MB to download, in a separate Python, without the Blender application. To do it by hand:
`python -m gcoordinator render --setup`. It needs gcoordinator 1.2 or later, and a Mac with Apple silicon, Windows,
or Linux (x86_64). bpy is licensed under the GPL and is not part of VibePrinting or gcoordinator.

**See an example in 3D:** with gcoordinator installed, `python -m gcoordinator view examples/zen_garden.py`

**Preview in VS Code instead of the browser:** tell the agent. It needs the
[gcoordinator extension](https://github.com/tomohiron907/gcoordinator-extension).

**Color the paths by speed or extrusion:** use the “Color” menu at the top right of the viewer.

</details>

## License

[MIT](LICENSE)
