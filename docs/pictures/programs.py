#!/usr/bin/env python3
"""Read the example inventory and the catalogue, and write docs/catalogue.md.

programs.py           write the page
programs.py --check   fail if the page is out of date
"""

import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
EXAMPLE = ROOT / "inventory/example"
PAGE = ROOT / "docs/catalogue.md"

INTRO = """# All programs

<!-- Written by docs/draw programs. Change the inventory or the catalogue, not this page. -->

The groups are those of [`inventory/example`](../inventory/example). The sources come
from [the catalogue](../roles/system/software/vars/main.yml). To add a program, see
[the inventory guide](inventory-and-software-catalog.md#common-changes).
"""


def load(path):
    return yaml.safe_load(path.read_text())


def categories(value, path=()):
    """Every (category, program) of a software list, at any depth."""
    if isinstance(value, dict):
        for name, below in value.items():
            yield from categories(below, (*path, name))
    elif isinstance(value, list):
        for item in value:
            yield from categories(item, path)
    elif value != "none":
        yield " / ".join(path).replace("_", " "), value


def software(path, name):
    return list(categories(load(path).get(name, {}))) if path.exists() else []


MACHINES = load(EXAMPLE / "hosts.yml")["all"]
CATALOGUE = load(ROOT / "roles/system/software/vars/main.yml")["software_catalogue"]
GROUPS = {name: software(EXAMPLE / f"group_vars/{name}.yml", f"software_{name}") for name in MACHINES["children"]}


def groups_of(machine):
    return [name for name, group in MACHINES["children"].items() if machine in group["hosts"]]


def programs_of(machine):
    """The names a machine gets: those of its groups and its own."""
    found = software(EXAMPLE / f"host_vars/{machine}.yml", "software_host")
    for group in groups_of(machine):
        found = found + GROUPS[group]
    return {program for _, program in found}


def source(program):
    entry = CATALOGUE[program]
    if "repository" in entry:
        return "Vendor's repository"
    for key, text in (("flatpak", "Flathub"), ("deb", "Downloaded `.deb`"), ("file", "Downloaded file")):
        if key in entry:
            return text
    return "Debian"


def table(rows):
    lines = ["| Program | For | Source | Dotfiles |", "| --- | --- | --- | --- |"]
    for category, program in rows:
        packages = " ".join(f"`{package}`" for package in CATALOGUE[program].get("dotfiles", []))
        lines.append(f"| {program} | {category} | {source(program)} | {packages} |".replace("  |", " |"))
    return "\n".join(lines) + "\n"


def page():
    parts = [INTRO]
    for name, rows in GROUPS.items():
        parts.append(f"## {name}\n\n{table(rows)}")
    used = {program for rows in GROUPS.values() for _, program in rows}
    rest = [("", program) for program in sorted(CATALOGUE.keys() - used)]
    if rest:
        parts.append(f"## In no example group\n\n{table(rest)}")
    return "\n".join(parts)


if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        if not PAGE.exists() or PAGE.read_text() != page():
            sys.exit("docs/catalogue.md is out of date. Run docs/draw programs")
    elif sys.argv[1:]:
        sys.exit(__doc__)
    else:
        PAGE.write_text(page())
        print("Wrote docs/catalogue.md")
