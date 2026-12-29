#!/usr/bin/env python3
"""Make one web page for each picture of the README.

pictures.py DOTFILES FOLDER   DOTFILES has the style and the colours
"""

import re
import sys
from html import escape
from pathlib import Path

from programs import CATALOGUE, EXAMPLE, GROUPS, groups_of, programs_of

THEME = "tokyo-night-dark"
WIDTH = 1600
TITLE = "linux-environment-iac"
SUBTITLE = "Every machine, built from one description."

# The note of each group: colour, purpose and some of its programs. The colour is
# a name in the polybar.ini of the theme. A program that leaves its group stops
# the drawing, and so does a new group without a note.
NOTES = {
    "base": ("success", "every machine", ["i3", "rofi", "tmux"]),
    "dev": ("highlight", "development", ["docker", "go", "rust"]),
    "design": ("orange", "media and CAD", ["blender", "gimp", "kdenlive"]),
    "ai": ("warn", "AI tools", ["claude-code", "codex"]),
    "games": ("foreground", "for fun", ["steam"]),
    "rc": ("red", "drones, planes", ["betaflight", "inav", "gyroflow"]),
    "radio": ("secondary", "ham, satellites", ["wsjtx", "gqrx", "gpredict"]),
    "maker": ("blue", "3D print, laser", ["orcaslicer", "openscad"]),
}
# The program that is followed from its group to its configuration.
FOLLOWED = "alacritty"


def check():
    if set(NOTES) != set(GROUPS):
        sys.exit(f"docs/pictures/pictures.py: NOTES and the example groups differ: {', '.join(set(NOTES) ^ set(GROUPS))}")
    for group, (_, _, shown) in NOTES.items():
        gone = set(shown) - {program for _, program in GROUPS[group]}
        if gone:
            sys.exit(f"docs/pictures/pictures.py: not in group {group}: {', '.join(gone)}")


def note(title, hint, lines, left, top, width, colour):
    return (
        f'<div class="note" style="left:{left}px;top:{top}px;width:{width}px;background:var(--{colour})">'
        f"<b>{title}</b><i>{hint}</i>{''.join(f'<p>{escape(line)}</p>' for line in lines)}</div>"
    )


def window(title, hint, left, top, width, height, text=""):
    return (
        f'<div class="window" style="left:{left}px;top:{top}px;width:{width}px;height:{height}px">'
        f"<header><strong>{title}</strong><em>{hint}</em></header><pre>{text}</pre></div>"
    )


def arrow(left, top, turn=0):
    return f'<div class="arrow" style="left:{left}px;top:{top}px;transform:rotate({turn}deg)">&#xf061;</div>'


def key(text):
    return f'<span class="key">{text}</span>'


def value(text):
    return f'<span class="value">{text}</span>'


def banner():
    tiles = "".join(f'<span style="background:var(--{colour})">{group}</span>' for group, (colour, *_) in NOTES.items())
    return 300, f"<h1><em>/</em>{TITLE}</h1><p>{SUBTITLE}</p><div>{tiles}</div>"


def machines():
    """A window for each machine, with a note for every group it is in."""
    body, left = "", 40
    for machine, columns in (("desktop-1", 4), ("laptop-1", 2)):
        groups = [group for group in NOTES if group in groups_of(machine)]
        width = columns * 244 + 14
        body += window(machine, f"{len(groups)} groups, {len(programs_of(machine))} programs", left, 40, width, 500)
        for number, group in enumerate(groups):
            colour, purpose, shown = NOTES[group]
            row, column = divmod(number, columns)
            body += note(group, len({program for _, program in GROUPS[group]}), [purpose, *shown],
                         left + 16 + column * 244, 112 + row * 212, 226, colour)
        left += width + 28
    return 580, body


def program():
    """One program, from its line in a group to its linked configuration."""
    entry = CATALOGUE[FOLLOWED]
    package, link = entry["apt"][0], entry["dotfiles"][0]
    category = next(category for category, name in GROUPS["base"] if name == FOLLOWED).split(" / ")
    lines = [f"{'  ' * depth}{key(name)}:" for depth, name in enumerate(["software_base", *category])]
    group = "\n".join(lines) + f" {value(FOLLOWED)}"
    catalogue = f"{key(FOLLOWED)}:\n  {key('apt')}: [{value(package)}]\n  {key('dotfiles')}: [{value(link)}]"
    return 590, (
        window("group_vars/base.yml", "inventory", 40, 170, 430, 220, group)
        + arrow(496, 250)
        + window("software/vars/main.yml", "catalogue", 560, 170, 470, 220, catalogue)
        + arrow(1056, 190, -30)
        + arrow(1056, 330, 30)
        + window("/", "root: this project", 1130, 40, 430, 170, f"$ apt install {value(package)}")
        + window("~/", "home: the dotfiles", 1130, 330, 430, 190,
                 f"~/.config/{FOLLOWED}\n  &#xf061; ~/.dotfiles/{value(link)}")
        + note("1 Name it", "", ["A group lists what its", "machines need."], 110, 350, 300, "success")
        + note("2 Describe it once", "", ["Where it comes from, and", "which dotfiles it has."], 640, 350, 320, "warn")
        + note("3 Install", "", ["On each machine of the group."], 1170, 152, 360, "orange")
        + note("4 Link", "", ["Stow links its configuration."], 1170, 465, 360, "highlight")
    )


def main(dotfiles, folder):
    check()
    try:
        colours = (dotfiles / "themes" / THEME / "polybar.ini").read_text()
        style = (dotfiles / "docs/demo/style.css").read_text()
    except FileNotFoundError as error:
        sys.exit(f"The dotfiles have the style of the pictures, but this file is missing: {error.filename}")
    variables = "".join(f"--{name}:{colour};" for name, colour in re.findall(r"^([\w-]+) = (#\w+)", colours, re.M))
    style += (Path(__file__).parent / "style.css").read_text()
    for draw in (banner, machines, program):
        height, body = draw()
        (folder / f"{draw.__name__}.html").write_text(
            f"""<!doctype html><meta charset="utf-8"><style>
:root {{ {variables} }}
body {{ width: {WIDTH}px; height: {height}px }}
{style}</style><body class="{draw.__name__}">{body}"""
        )


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(Path(sys.argv[1]), Path(sys.argv[2]))
