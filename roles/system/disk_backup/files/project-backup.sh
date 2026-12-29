#!/usr/bin/env bash
# Back up local projects to the mounted backup disk.

set -euo pipefail

device=${1:?Usage: project-backup.sh /dev/<partition>}
source_dir=${PROJECT_BACKUP_SOURCE:?Set it in /etc/disk-backup/backup.env}
target_subdir=${PROJECT_BACKUP_TARGET:-backups/projects}
mount_timeout=${BACKUP_MOUNT_TIMEOUT:-60}

mountpoint=
for ((second = 0; second <= mount_timeout; second++)); do
    mountpoint=$(findmnt -nr -S "$device" -o TARGET | head -n 1)
    [[ -n "$mountpoint" ]] && break
    sleep 1
done

if [[ -z "$mountpoint" ]]; then
    printf 'Backup device is not mounted: %s\n' "$device" >&2
    exit 1
fi

target_dir="$mountpoint/$target_subdir"
mkdir -p "$target_dir"

rsync -aHAX --delete --info=stats2,progress2 "$source_dir"/ "$target_dir"/
