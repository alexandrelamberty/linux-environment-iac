# All programs

<!-- Written by docs/draw programs. Change the inventory or the catalogue, not this page. -->

The groups are those of [`inventory/example`](../inventory/example). The sources come
from [the catalogue](../roles/system/software/vars/main.yml). To add a program, see
[the inventory guide](inventory-and-software-catalog.md#common-changes).

## base

| Program | For | Source | Dotfiles |
| --- | --- | --- | --- |
| rofi | desktop / application launcher | Debian | `config/rofi` |
| picom | desktop / compositor | Debian | `config/picom` |
| lightdm | desktop / display manager | Debian | |
| x11 | desktop / display protocol | Debian | |
| arandr | desktop / display settings | Debian | |
| dunst | desktop / notification system | Debian | `config/dunst` |
| polybar | desktop / status bar | Debian | `config/polybar` |
| i3 | desktop / window manager | Debian | `config/i3` `bin/i3` |
| pandoc | core / document converter | Debian | |
| zathura | core / document viewer | Debian | `config/zathura` |
| ranger | core / file manager | Debian | `config/ranger` |
| thunar | core / file manager | Debian | |
| fzf | core / finder | Debian | `config/fzf` |
| sxiv | core / image viewer | Debian | |
| tmux | core / multiplexer | Debian | `config/tmux` `bin/tmux` |
| tmux-continuum | core / multiplexer | Downloaded file | |
| tmux-resurrect | core / multiplexer | Downloaded file | |
| zsh | core / shell | Debian | `config/zsh` `config/ls` |
| sc | core / spreadsheet | Debian | `config/sc` |
| alacritty | core / terminal | Debian | `config/alacritty` |
| vlc | media / audio player | Debian | |
| mpv | media / video player | Debian | `config/mpv` |
| neovim | development / text editor | Downloaded file | `config/nvim` |
| git | development / vcs | Debian | `config/git` |
| protonvpn | internet / vpn | Vendor's repository | |
| brave | internet / browser | Vendor's repository | `config/brave` |
| protonmail | internet / communication / email client | Downloaded `.deb` | |
| discord | internet / communication / messaging apps | Downloaded `.deb` | |
| signal-desktop | internet / communication / messaging apps | Vendor's repository | |
| telegram-desktop | internet / communication / messaging apps | Flathub | |
| transmission | internet / communication / p2p apps | Debian | |
| proxmox-backup-client | utilities / backup | Vendor's repository | |
| blueman | utilities / bluetooth manager | Debian | |
| galculator | utilities / calculator | Debian | |
| curl | utilities / cli tools | Debian | |
| xclip | utilities / clipboard manager | Debian | |
| gpick | utilities / color picker | Debian | |
| gparted | utilities / disk management | Debian | |
| gnome-keyring | utilities / keyring | Debian | |
| nmcli | utilities / network manager | Debian | |
| keepassxc | utilities / password manager | Debian | |
| cups | utilities / printing | Debian | |
| remmina | utilities / remote desktop client | Debian | |
| screenkey | utilities / screen key | Debian | |
| i3lock | utilities / screensaver | Debian | |
| maim | utilities / screenshot tool | Debian | |
| pulsemixer | utilities / sound manager | Debian | |
| fastfetch | utilities / system info | Debian | |
| htop | utilities / system monitor | Debian | |
| alsa-utils | utilities / volume control | Debian | |
| nitrogen | utilities / wallpaper | Debian | |
| unclutter | utilities / x11 helpers | Debian | |

## dev

| Program | For | Source | Dotfiles |
| --- | --- | --- | --- |
| vscode | development / ide | Vendor's repository | |
| arduino | development / ide | Debian | |
| c | development / language | Debian | |
| clang | development / language | Debian | |
| cpp | development / language | Debian | |
| csharp | development / language | Debian | |
| go | development / language | Debian | |
| lua | development / language | Debian | |
| node | development / language | Debian | |
| python | development / language | Debian | |
| rust | development / language | Debian | |
| cloc | development / tools | Debian | |
| docker | development / tools | Debian | |
| go-task | development / tools | Downloaded file | |
| postman | development / tools | Downloaded file | |

## design

| Program | For | Source | Dotfiles |
| --- | --- | --- | --- |
| audacity | media / editing tools / audio | Debian | |
| gimp | media / editing tools / image | Debian | |
| kdenlive | media / editing tools / video | Debian | |
| freecad | media / graphics / cad | Debian | |
| blender | media / graphics / modeling | Debian | |
| inkscape | media / graphics / vector | Debian | |
| obs | media / streaming | Debian | |

## games

| Program | For | Source | Dotfiles |
| --- | --- | --- | --- |
| steam | games / launcher | Debian | |

## rc

| Program | For | Source | Dotfiles |
| --- | --- | --- | --- |
| betaflight | rc / flight controller | Downloaded `.deb` | |
| inav | rc / flight controller | Downloaded `.deb` | |
| qgroundcontrol | rc / ground station | Downloaded file | |
| edgetx-companion | rc / radio transmitter | Downloaded file | |
| expresslrs | rc / radio link | Flathub | |
| gyroflow | rc / video stabilizer | Downloaded file | |
| dfu-util | rc / firmware flashing | Debian | |
| stlink | rc / firmware flashing | Debian | |

## radio

| Program | For | Source | Dotfiles |
| --- | --- | --- | --- |
| fldigi | ham / digital modes | Debian | |
| wsjtx | ham / digital modes | Debian | |
| js8call | ham / digital modes | Debian | |
| flrig | ham / radio control | Debian | |
| hamlib | ham / radio control | Debian | |
| chirp | ham / handheld programming | Debian | |
| direwolf | ham / aprs | Debian | |
| xastir | ham / aprs | Debian | |
| qsstv | ham / slow scan tv | Debian | |
| pat | ham / winlink | Debian | |
| klog | ham / logbook | Debian | |
| trustedqsl | ham / logbook | Debian | |
| voacapl | ham / propagation | Debian | |
| gqrx | sdr / receiver | Debian | |
| rtl-sdr | sdr / dongle tools | Debian | |
| gnuradio | sdr / toolkit | Debian | |
| inspectrum | sdr / signal analysis | Debian | |
| multimon-ng | sdr / decoder | Debian | |
| rtl-433 | sdr / decoder | Debian | |
| gpredict | satellite / tracking | Debian | |
| satdump | satellite / decoder | Debian | |
| gr-satellites | satellite / decoder | Debian | |
| stellarium | satellite / sky map | Debian | |

## maker

| Program | For | Source | Dotfiles |
| --- | --- | --- | --- |
| orcaslicer | 3d printing / slicer | Flathub | |
| prusa-slicer | 3d printing / slicer | Debian | |
| cura | 3d printing / slicer | Flathub | |
| freecad | 3d printing / modeling | Debian | |
| openscad | 3d printing / modeling | Debian | |
| meshlab | 3d printing / mesh repair | Debian | |
| lightburn | laser cutting / control | Downloaded file | |
| rayforge | laser cutting / control | Flathub | |
| bcnc | laser cutting / gcode sender | Debian | |
| inkscape | laser cutting / drawing | Debian | |

## ai

| Program | For | Source | Dotfiles |
| --- | --- | --- | --- |
| claude-desktop | ai / desktop app | Vendor's repository | |
| chatgpt | ai / desktop app | Downloaded `.deb` | |
| opencode | ai / coding cli | Downloaded file | `config/opencode` |
| claude-code | ai / coding cli | Vendor's repository | |
| codex | ai / coding cli | Downloaded file | |

## In no example group

| Program | For | Source | Dotfiles |
| --- | --- | --- | --- |
| gdm | | Debian | |
| sddm | | Debian | |
| slack | | Downloaded `.deb` | |
| tor | | Debian | |
| torbrowser-launcher | | Flathub | |
