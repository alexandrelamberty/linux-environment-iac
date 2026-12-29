"""Read program names from the categories in the inventory."""
from ansible.errors import AnsibleFilterError


def software_names(value, place=''):
    """Return every program in nested categories; "none" means no program."""
    if isinstance(value, dict):
        return [name for key, item in value.items() for name in software_names(item, f'{place}.{key}'.lstrip('.'))]
    if isinstance(value, (list, tuple)):
        return [name for item in value for name in software_names(item, place)]
    if isinstance(value, str) and value.strip():
        return [] if value == 'none' else [str(value)]
    raise AnsibleFilterError(f'{place} has no program name. Write "none" if you do not want one.')


class FilterModule:
    def filters(self):
        return {'software_names': software_names}
