# Playbooks and Operations

This document describes operational playbooks and safe usage patterns.

## Available Playbooks

- `playbooks/setup.yml`: full host provisioning and reconciliation.
- `playbooks/operations/update.yml`: upgrades all APT and Flatpak packages. It
  reboots only with `make update REBOOT=yes`.
- `playbooks/operations/backup.yml`: runs the backup now.
- `playbooks/operations/restore.yml`: restores one folder of a snapshot.
- `playbooks/operations/shutdown.yml`: controlled shutdown operations.
- `playbooks/operations/wipe.yml`: destructive wipe flow (guarded).
- `playbooks/diagnostics/debug.yml`: diagnostics and variable visibility.

## Recommended Execution Pattern

1. Validate first with syntax and dry-run.
2. Limit execution to the intended host(s).
3. Apply in normal mode only after reviewing `--check --diff` output.

## Example Commands

```bash
ansible-playbook playbooks/setup.yml -i inventory/hosts.yml --syntax-check
ansible-playbook playbooks/setup.yml -i inventory/hosts.yml --check --diff --limit <host>
ansible-playbook playbooks/setup.yml -i inventory/hosts.yml --limit <host> -K
```

## Backup and Restore

`setup.yml` installs a daily job on each machine that backs up the folders in
`backup` to Proxmox Backup Server. It needs `backup_password`. Add it with
`make vault`, as described in [Secrets](inventory-and-software-catalog.md#secrets).

Without a password, the setup says that no backup is running.

```bash
make backup                          # run it now and wait for the result
systemctl list-timers proxmox-backup-job.timer
make restore HOST=<host>             # lists the snapshots
make restore HOST=<host> SNAPSHOT=host/<host>/2026-12-27T21:00:00Z
```

A restore goes to `/var/restore/home`, never over the current files. Use
`-e restore_folder=etc` for the other folder.

## Wipe Safety

`playbooks/operations/wipe.yml` is destructive by design.

- Review variables and confirmation gates before execution.
- Always run `--check --diff` first.
- Prefer explicit host limits and maintenance windows.
