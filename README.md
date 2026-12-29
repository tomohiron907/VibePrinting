# VibePrinting

A skill for making 3D prints together with a coding agent.
The agent writes the nozzle's toolpaths in Python with [gcoordinator](https://github.com/tomohiron907/gcoordinator), checks them, and shows them to you in 3D before anything is printed.

- gcoordinator (the library) gives the facts: the G-code, a report (size, time, warnings), images and a 3D viewer.
- VibePrinting (this skill) gives the steps and the judgment: agree on what to make, check it, show it to you, and ask you whether to print it.

## What is inside

```
skills/vibe-printing/SKILL.md                     the skill: the steps the agent follows
skills/vibe-printing/references/print-judgment.md rules of thumb for shapes that print well
skills/vibe-printing/scripts/judge.py             checks a print against those rules
skills/vibe-printing/scripts/wipe.py              wipes the nozzle before travels, to hide strings
.claude-plugin/                                   Claude Code plugin and marketplace metadata
```

## Requirements

- [Claude Code](https://claude.com/claude-code)
- Python 3.10 or later

You do not need to install gcoordinator yourself. When it starts, the agent checks your project's Python environment, installs gcoordinator if it is missing, and updates it if it is not the latest release.
To install it by hand:

```bash
pip install -U gcoordinator      # or: uv add gcoordinator
```

If you installed a local copy of gcoordinator in editable mode, the agent uses it as it is.

## Install

In Claude Code, add this repository as a marketplace, then install the plugin:

```
/plugin marketplace add tomohiron907/VibePrinting
/plugin install vibe-printing@vibe-printing
```

To update it, run `/plugin marketplace update vibe-printing`.

To use it without installing the plugin, clone the repository and load it, or copy the skill's folder:

```bash
git clone https://github.com/tomohiron907/VibePrinting.git
claude --plugin-dir ./VibePrinting
# or
cp -r VibePrinting/skills/vibe-printing ~/.claude/skills/
```

## Usage

Open Claude Code in your project's folder and say what you want to make, for example "I want to make a vase 60 mm in diameter".
The agent asks which printer and filament you use, writes the script and checks it.
Every time it finishes or changes a print, it shows you the result in a 3D viewer in the browser (if you prefer VS Code, say so).
In the viewer, you can click paths to point at the part you mean, and use the "Color" menu at the top right to color them by speed or extrusion.
The agent saves the file to print only after you say it is ready, and never sends anything to a printer.

## License

MIT License ([LICENSE](LICENSE))
