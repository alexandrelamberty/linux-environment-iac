# Validation and Testing

Use this guide to validate playbooks before applying changes.

## Fast Validation

```bash
ansible-playbook playbooks/setup.yml -i inventory/hosts.yml --syntax-check
ansible-playbook playbooks/setup.yml -i inventory/hosts.yml --list-tasks
ansible-lint playbooks/**/*.yml roles/**/*.yml
```

## Dry-Run on Real Inventory

```bash
ansible-playbook playbooks/setup.yml -i inventory/hosts.yml --check --diff --limit <host>
```

## Local Dry-Run (Control Node)

Useful for role/task validation without SSH target connectivity.

```bash
ansible-playbook playbooks/setup.yml -i 'localhost,' -c local --check --diff -e ansible_become=false
```

If playbooks rely on inventory variables, pass the expected variable files explicitly.

```bash
ansible-playbook playbooks/setup.yml -i 'localhost,' -c local --check --diff \
  -e @inventory/group_vars/all/vars.yml -e ansible_become=false
```

## Makefile Shortcuts

```bash
make setup-check
make lint
make check-inventory
make check-examples
make test-inventory
```

## Troubleshooting Tips

- A trial run does not add vendor repositories and does not install downloaded
  `.deb` files, so those programs are only checked in a normal run.

- Use `--limit <host>` to reduce blast radius while testing.
- Use `--list-hosts` to confirm inventory targeting.
- Prefer fixing inventory/vars mismatches before changing role code.

The tests use local check mode with a made-up inventory. They need Python with
PyYAML, and Ansible.

## Before a commit

A hook stops a commit that contains a key, a private address, a home path or the real
inventory. It needs [gitleaks](https://github.com/gitleaks/gitleaks). Turn it on once
in each clone:

```bash
git config core.hooksPath .githooks
```
