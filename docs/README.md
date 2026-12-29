# Documentation

| Path | Holds |
| --- | --- |
| [`inventory-and-software-catalog.md`](inventory-and-software-catalog.md) | How to add machines, groups, programs and secrets |
| [`operations.md`](operations.md) | How to update, back up, restore and wipe |
| [`testing.md`](testing.md) | How to try a change without touching a machine |
| [`catalogue.md`](catalogue.md) | All programs, read from the example inventory and the catalogue |
| `images/` | The pictures in the main README |
| `draw` | Writes `catalogue.md` and `images/` |
| `pictures/` | What `draw` uses |

```bash
docs/draw programs   # after a change to the example inventory or the catalogue
docs/draw check      # fails if catalogue.md is out of date
docs/draw images     # after the same changes, or a change to the look
```

`make test-inventory` runs the check too.

## The pictures

They show `inventory/example`. The real inventory is never read, so nothing private
can end up in them. The numbers and the lines of code come from the files, and
drawing stops if a program or a group that a note shows is gone. The notes are in
`pictures/pictures.py`.

The style and the colours come from the
[dotfiles](https://github.com/alexandrelamberty/dotfiles), so both projects look the
same. Drawing needs them in `~/.dotfiles`, or in the folder that `DOTFILES` names. It
also needs Chromium or Chrome, `pngquant` and the Iosevka Nerd Font.
