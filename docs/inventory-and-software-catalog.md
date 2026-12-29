# Inventory and Software Catalogue

A machine joins groups, a group names its programs by category, and the catalogue
says how each program is installed.

`inventory/example` is a complete inventory. The real one has the same layout in
`inventory/` and is ignored by Git.

| File | Holds |
| --- | --- |
| `hosts.yml` | The machines and the groups they are in |
| `group_vars/all.yml` | Settings for every machine; or `group_vars/all/`, see [Secrets](#secrets) |
| `group_vars/<group>.yml` | The programs of that group, in `software_<group>` |
| `host_vars/<machine>.yml` | Only what differs on that machine; optional |

## Programs by category

```yaml
# group_vars/base.yml
software_base:
  core:
    terminal: alacritty
    file_manager: [ranger, thunar]
  internet:
    news_reader: none
```

The categories say what a program is for. They can be nested, and you can add your
own: only the program names are installed. Write one name, a list of names, or
`none`. Groups add up, so a machine in `base` and `design` gets both.

## Common changes

**Add a program.** Add it to a category of a group. If it is new, describe it in
`roles/system/software/vars/main.yml` first:

```yaml
alacritty: {apt: [alacritty], dotfiles: [config/alacritty]}
telegram: {flatpak: org.telegram.desktop}
```

**Remove a program.** Take it out of its category, then name it in
`software_absent`. Programs that are only taken out stay installed.

**Add a machine.** Add it to `hosts.yml` under `hosts` and under its groups.

**Remove a machine.** Delete those lines, and its `host_vars` file if it has one.

**Add a group.** Add it to `hosts.yml` and create `group_vars/<group>.yml` with
`software_<group>`. The names must match: Ansible keeps only one value when two
groups set the same variable, so each group needs its own.

## The catalogue

| Key | Meaning |
| --- | --- |
| `apt` | Package names, from Debian or from `repository` |
| `repository` | A vendor's APT repository; skipped if the machine already has it |
| `i386` | The packages need 32-bit libraries |
| `flatpak` | An application ID on Flathub |
| `deb` | A file to download, with its package name and checksum |
| `file` | An AppImage, a binary or an archive to download, with its checksum |
| `user_groups` | Groups that give the user access to a device, such as `dialout` |
| `dotfiles` | Packages of the dotfiles repository to link with the program |

A `deb` is installed only when its package is missing. A version that is already
installed is never replaced, so raise the version here for new machines and let
existing ones update themselves.

A `file` goes to its own folder in `/opt/software`, with a link in
`/usr/local/bin`. Its keys are:

| Key | Meaning |
| --- | --- |
| `command` | The name you type to start it |
| `url`, `checksum` | Where it is, and its `sha256:` or `sha512:` checksum |
| `member` | For an archive, the path of the program inside it |
| `title`, `icon` | Optional; `title` adds it to the application menu |

Unlike a `deb`, a new checksum replaces the installed version. Many AppImages also
need a FUSE library; add it with `apt: [libfuse2t64]` in the same entry.

The Tmux plugins `tmux-resurrect` and `tmux-continuum` are `file` programs too. The
Tmux configuration starts their commands, so list them beside `tmux`.

When a program is published in several places, prefer them in this order: Debian,
the vendor's repository, Flathub, a `deb`, a `file`. The first ones update with the
system. A program that must be compiled or needs a long setup gets its own role.

New `user_groups` count from the next login.

## Mistakes

Every run starts with a check of all machines. An unknown name, a
category without a value, or a machine without software stops the run before
anything changes. `make check-inventory` runs only this check and
prints the programs of each machine.

## Other settings

- `software_login_shell`: the login shell of the user.
- `system.hostname`: only if it differs from the inventory name.
- `security.ssh_keys`: public keys that may log in. Put the shared list under
  `security_defaults` in `group_vars/all.yml`. A machine that sets its own list
  uses that one instead. Keys are added, never removed.
- `disk_backup_partition_uuid`: turns on the backup that starts when that disk is
  connected.
- `backup`: the daily job to Proxmox Backup Server. See [operations](operations.md).
- `storage.nfs.mounts`: shares, mounted when they are first opened.
- `security.firewall`: turns on UFW and lists the open ports. Ports that Docker
  publishes stay open, because Docker bypasses UFW.
- `remote_desktop`: installs XRDP. Open port 3389 in the firewall too.
- `fonts` and `themes`: installed for every user and the login screen. The font of
  the dotfiles, Iosevka, is always installed.
- `network`: a wired or Wi-Fi connection. Without it, connections stay as they are.
- `dotfiles_extra_packages`: dotfiles packages that no program brings.
- `vault_dotfiles_secrets`: private files for the dotfiles, see
  [Private files](#private-files-of-the-dotfiles).

GNOME Keyring is in the `base` group. LightDM unlocks it at login through its own
PAM configuration. This project never copies or changes the keyring itself.

## Secrets

Secrets are encrypted with Ansible Vault in `group_vars/all/vault.yml`. Other files
only name them, for example `"{{ vault_wifi_home }}"`. Start their names with
`vault_`.

Ansible reads the folder `group_vars/all/` or the file `group_vars/all.yml`, not
both. With secrets, the shared settings are in `group_vars/all/vars.yml`.

1. Create the vault password. Do this only once, because a new password cannot open
   old secrets. Keep a copy in a safe place.

   ```bash
   mkdir -p ~/.config/ansible
   (umask 077; openssl rand -base64 32 > ~/.config/ansible/vault-password)
   ```

2. Run `make vault` and write one line per secret:

   ```yaml
   vault_wifi_home: "the passphrase"
   ```

One file serves all machines, so a network they share is written once. A secret that
only one machine may have goes in `host_vars/<machine>/vault.yml`, with the settings
of that machine in `host_vars/<machine>/vars.yml`.

`make` finds the password by itself. Other commands need this first:

```bash
export ANSIBLE_VAULT_PASSWORD_FILE=~/.config/ansible/vault-password
```

### Private files of the dotfiles

The dotfiles are public, so they read addresses and accounts from
`~/.config/secrets`. Their `config/README.md` lists the files they know. Setup
writes the ones named in `vault_dotfiles_secrets` and leaves other files in that
folder alone. A file that is taken out of the list also stays, so delete it by hand.

Run `make vault` and add the list. The lines under `content: |` are the file, with
six spaces in front:

```yaml
vault_dotfiles_secrets:
  - name: git
    content: |
      [user]
        email = user@example.org
```

`inventory/example/group_vars/all.yml` shows every file. Ansible reads `{{`, `{%`
and `{#` as its own, so do not use them in these files.

## Who owns what

This project owns software and files that need root. The dotfiles own the home
folder, so roles must not write configuration there. The private files above are the
only exception.

A setup updates `~/.dotfiles` to the version on the server. It stops when that
folder has commits that are not on the server, so push them first. Files you
changed but did not commit stay, and that machine is then not updated.
