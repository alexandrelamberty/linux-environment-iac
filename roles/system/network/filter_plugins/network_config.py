"""Shared network schema validation for Ansible and the offline inventory checker."""
from copy import deepcopy
from ipaddress import IPv4Address, IPv4Interface
import re

DEFAULTS = {
    'manager': 'unmanaged', 'interface': '', 'connection_name': '',
    'type': 'ethernet', 'method': 'dhcp', 'address': '', 'gateway': '',
    'dns_servers': [], 'dns_search': [], 'ipv6': 'auto',
    'autoconnect': True, 'activate': False, 'mtu': 1500,
    'wifi': {},
}


def normalize_network(value):
    if not isinstance(value, dict):
        raise ValueError('network must be a dictionary')
    unknown = set(value) - set(DEFAULTS) - {'ignore_auto_dns'}
    if unknown:
        raise ValueError('Unknown network keys: ' + ', '.join(sorted(unknown)))
    result = deepcopy(DEFAULTS)
    result.update(deepcopy(value))
    if result['manager'] not in ('unmanaged', 'nmcli', 'networkd'):
        raise ValueError('network.manager must be unmanaged, nmcli, or networkd')
    if result['method'] not in ('dhcp', 'static'):
        raise ValueError('network.method must be dhcp or static')
    if result['type'] not in ('ethernet', 'wifi'):
        raise ValueError('network.type must be ethernet or wifi')
    if result['ipv6'] not in ('auto', 'disabled'):
        raise ValueError('network.ipv6 must be auto or disabled')
    for key in ('autoconnect', 'activate'):
        if not isinstance(result[key], bool):
            raise ValueError('network.' + key + ' must be a boolean')
    for key in ('dns_servers', 'dns_search'):
        if not isinstance(result[key], list) or not all(isinstance(x, str) for x in result[key]):
            raise ValueError('network.' + key + ' must be a list of strings')
    for ip in result['dns_servers']:
        try:
            IPv4Address(ip)
        except ValueError:
            raise ValueError('network.dns_servers must contain IPv4 addresses') from None
    for domain in result['dns_search']:
        if not re.fullmatch(r'[A-Za-z0-9](?:[A-Za-z0-9.-]*[A-Za-z0-9])?', domain):
            raise ValueError('network.dns_search contains an invalid search domain')
    result.setdefault('ignore_auto_dns', bool(result['dns_servers']))
    if not isinstance(result['ignore_auto_dns'], bool):
        raise ValueError('network.ignore_auto_dns must be a boolean')
    if result['ignore_auto_dns'] and not result['dns_servers']:
        raise ValueError('Explicit DNS servers are required when ignore_auto_dns is true')
    if type(result['mtu']) is not int or not 1280 <= result['mtu'] <= 9000:
        raise ValueError('network.mtu must be an integer between 1280 and 9000')
    if not isinstance(result['wifi'], dict) or set(result['wifi']) - {'ssid', 'psk'}:
        raise ValueError('network.wifi accepts only ssid and psk')
    if result['manager'] == 'unmanaged':
        if result['activate']:
            raise ValueError('Cannot activate unmanaged networking')
        return result
    if not isinstance(result['interface'], str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,14}', result['interface']):
        raise ValueError('Set network.interface to a concrete interface name (no wildcards)')
    result['connection_name'] = result['connection_name'] or 'ansible-' + result['interface']
    if not isinstance(result['connection_name'], str) or any(ord(c) < 32 for c in result['connection_name']):
        raise ValueError('network.connection_name must be a printable string')
    if result['method'] == 'static':
        try:
            if '/' not in result['address']:
                raise ValueError()
            IPv4Interface(result['address'])
            if result['gateway']:
                IPv4Address(result['gateway'])
        except (ValueError, TypeError):
            raise ValueError('Static networking requires an IPv4 address/prefix and an optional IPv4 gateway') from None
    elif result['address'] or result['gateway']:
        raise ValueError('DHCP must not specify address or gateway; remove inherited static values')
    if result['type'] == 'wifi':
        if result['manager'] != 'nmcli':
            raise ValueError('Wi-Fi is supported only by the nmcli backend')
        ssid, psk = result['wifi'].get('ssid'), result['wifi'].get('psk')
        if not isinstance(ssid, str) or not 1 <= len(ssid.encode()) <= 32 or any(ord(c) < 32 for c in ssid):
            raise ValueError('Wi-Fi requires a printable SSID of 1 to 32 bytes')
        if not isinstance(psk, str) or not (8 <= len(psk) <= 63 or re.fullmatch(r'[A-Fa-f0-9]{64}', psk)):
            raise ValueError('Wi-Fi requires a WPA-PSK passphrase (use Ansible Vault)')
        if any(ord(c) < 32 for c in psk):
            raise ValueError('Wi-Fi passphrase must not contain control characters')
    elif result['wifi']:
        raise ValueError('network.wifi is only valid with type: wifi')
    return result


def keyfile_escape(value):
    return str(value).replace('\\', '\\\\').replace(' ', '\\s')


class FilterModule:
    def filters(self):
        return {'network_normalize': normalize_network, 'network_keyfile_escape': keyfile_escape}
