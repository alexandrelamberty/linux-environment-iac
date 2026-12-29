![linux-environment-iac: every machine, built from one description](docs/images/banner.png)

My Linux machines, described in one place and set up with Ansible. A machine
joins groups, a group names its programs, and one command installs them with
their settings. The desktop itself lives in my
[dotfiles](https://github.com/alexandrelamberty/dotfiles).

[Machines](#machines-and-groups) · [How it works](#how-a-program-gets-installed) ·
[Commands](#commands) · [All programs](docs/catalogue.md) · [Start](#set-up-a-machine)

## Machines and groups

![Two example machines, each covered with a note for every group it is in](docs/images/machines.png)

A machine gets the programs of every group it is in. Adding a machine is a few
lines in `hosts.yml`. A file of its own is only for what must differ.

## How a program gets installed

![Alacritty, from its line in a group to the installed program and its linked configuration](docs/images/program.png)

The catalogue knows where each program comes from: Debian, a vendor's repository,
Flathub, or a download with a checksum. It also knows which package of the
dotfiles belongs to it.

| | This project | [The dotfiles](https://github.com/alexandrelamberty/dotfiles) |
| --- | --- | --- |
| Owns | `/`, everything that needs root | `~/`, the home folder |
| Holds | Programs, services, fonts, firewall, backup, private files | Keys, colours, scripts |
| Changes with | `make setup` | An edit, at once |

## What a setup does

| Step | Roles |
| --- | --- |
| Check every machine's lists; a mistake stops the run here | `software` |
| Prepare the system | `timezone` `locale` `apt_sources_fix` `hostname` `ssh_keys` `network` |
| Install the programs | `software` |
| Add storage and the look | `storage` `fonts` `themes` `display_manager` |
| Add remote desktop and backups | `remote_desktop` `proxmox_backup` `disk_backup` |
| Link the dotfiles | `dotfiles` |
| Close the ports, last | `security` |

Each role has a tag with a similar name, so `--tags software` runs only that part.

## Commands

| I want to | Command |
| --- | --- |
| See what each machine gets | `make check-inventory` |
| Set up all machines | `make setup` |
| Upgrade all packages | `make update` |
| Edit the secrets | `make vault` |
| Back up now | `make backup` |
| List the backups of a machine | `make restore HOST=<machine>` |
| See the rest | `make help` |

`make wipe` is destructive. Read [its safeguards](docs/operations.md#wipe-safety) first.

## Set up a machine

You need Ansible here, and SSH and sudo there.

```bash
git clone https://github.com/alexandrelamberty/linux-environment-iac.git
cd linux-environment-iac
cp -r inventory/example/. inventory/     # then describe your machines
make check-inventory                     # connects to nothing
ansible-playbook playbooks/setup.yml -K --limit <machine> --check --diff
ansible-playbook playbooks/setup.yml -K --limit <machine>
```

Git ignores the real inventory. Secrets are encrypted with Ansible Vault, and the
other files only name them.

## Documentation

| Page | Read it to |
| --- | --- |
| [All programs](docs/catalogue.md) | See every program, its source and its groups |
| [Inventory and catalogue](docs/inventory-and-software-catalog.md) | Add a machine, a group, a program or a secret |
| [Operations](docs/operations.md) | Update, back up, restore or wipe |
| [Testing](docs/testing.md) | Try a change without touching a machine |

My own files are under the [MIT licence](LICENSE).
