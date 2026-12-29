# Makefile at project root

INVENTORY=inventory/hosts.yml
VAULT_FILE=$(wildcard $(HOME)/.config/ansible/vault-password)
VAULT_VARS=inventory/group_vars/all/vault.yml
# Every target can read group_vars/all/vault.yml once the password file exists.
ifneq ($(VAULT_FILE),)
export ANSIBLE_VAULT_PASSWORD_FILE=$(VAULT_FILE)
endif
ANSIBLE_PLAYBOOK=ansible-playbook -i $(INVENTORY)
ANSIBLE=ansible -i $(INVENTORY)

# Default target
.PHONY: help
help:
	@echo "Available targets:"
	@echo "  ping             - Ping all hosts"
	@echo "  setup            - Run full setup playbook"
	@echo "  update           - Upgrade all packages (REBOOT=yes also reboots if needed)"
	@echo "  backup           - Back up now"
	@echo "  restore          - Restore to a new folder: make restore HOST=... SNAPSHOT=..."
	@echo "  shutdown         - Run shutdown playbook"
	@echo "  wipe             - Run wipe playbook"
	@echo "  debug            - Run debug playbook"
	@echo "  setup-check      - Syntax-check setup playbook"
	@echo "  format           - Auto-fix YAML/Ansible style issues"
	@echo "  format-check     - Check YAML/Ansible style without changing files"
	@echo "  lint             - Run ansible-lint"
	@echo "  check-inventory  - Check the inventory and list the software of each machine"
	@echo "  check-examples   - Check the example inventory"
	@echo "  test-inventory   - Run the tests"
	@echo "  vault            - Edit the encrypted secrets"

# Ping all nodes
.PHONY: ping
ping:
	$(ANSIBLE) all -m ping

# Main project playbooks
.PHONY: setup
setup:
	$(ANSIBLE_PLAYBOOK) playbooks/setup.yml -K

.PHONY: update
update:
	$(ANSIBLE_PLAYBOOK) playbooks/operations/update.yml -e update_reboot=$(or $(REBOOT),no) -K

.PHONY: backup
backup:
	$(ANSIBLE_PLAYBOOK) playbooks/operations/backup.yml -K

.PHONY: restore
restore:
	$(ANSIBLE_PLAYBOOK) playbooks/operations/restore.yml --limit $(or $(HOST),none) -e restore_snapshot=$(SNAPSHOT) -K

.PHONY: shutdown
shutdown:
	$(ANSIBLE_PLAYBOOK) playbooks/operations/shutdown.yml -K

.PHONY: wipe
wipe:
	$(ANSIBLE_PLAYBOOK) playbooks/operations/wipe.yml -K

.PHONY: debug
debug:
	$(ANSIBLE_PLAYBOOK) playbooks/diagnostics/debug.yml -K

# Checks
.PHONY: setup-check
setup-check:
	$(ANSIBLE_PLAYBOOK) playbooks/setup.yml --syntax-check

.PHONY: lint
lint:
	ansible-lint playbooks roles inventory

.PHONY: format
format:
	ansible-lint --write playbooks roles inventory

.PHONY: format-check
format-check:
	ansible-lint playbooks roles inventory

.PHONY: check-inventory
check-inventory:
	ansible-playbook -i $(INVENTORY) playbooks/diagnostics/check.yml

# Opens the encrypted secrets in your editor and creates the file the first time.
.PHONY: vault
vault:
	@test -n "$(VAULT_FILE)" || { echo "Create ~/.config/ansible/vault-password first, see docs/inventory-and-software-catalog.md"; exit 1; }
	@if [ -f $(VAULT_VARS) ]; then ansible-vault edit $(VAULT_VARS); else ansible-vault create $(VAULT_VARS); fi

.PHONY: check-examples test-inventory
check-examples:
	ansible-playbook -i inventory/example playbooks/diagnostics/check.yml

test-inventory:
	python3 -m unittest discover -s tests -p 'test_inventory.py'
