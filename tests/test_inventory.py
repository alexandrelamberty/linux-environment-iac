"""Tests of the inventory rules; no SSH, package changes, or credentials."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
import zipfile

import yaml

ROOT = Path(__file__).resolve().parents[1]
CATALOGUE = yaml.safe_load((ROOT / 'roles/system/software/vars/main.yml').read_text())['software_catalogue']


def play(tasks, groups=('base',), check=True, extra=None, **variables):
    """Run tasks on one local machine that is in the given groups."""
    with tempfile.TemporaryDirectory(prefix='inventory-test-') as directory:
        host = {'machine': {'ansible_connection': 'local', **variables}}
        inventory = {'all': {'hosts': host, 'children': {name: {'hosts': {'machine': None}} for name in groups}}}
        (Path(directory) / 'hosts.yml').write_text(yaml.safe_dump(inventory))
        path = Path(directory) / 'play.json'
        path.write_text(json.dumps([{'hosts': 'all', 'gather_facts': False, 'tasks': tasks}]))
        env = dict(os.environ, ANSIBLE_LOCAL_TEMP=directory, ANSIBLE_REMOTE_TEMP=directory,
                   ANSIBLE_ROLES_PATH=str(ROOT / 'roles/system'), ANSIBLE_BECOME_ASK_PASS='False')
        result = subprocess.run(['ansible-playbook', str(path), '-i', directory + '/hosts.yml', '-e', json.dumps(extra or {}),
                                 *(['--check'] if check else [])],
                                env=env, capture_output=True, text=True, cwd=directory)
        return result.returncode == 0, result.stdout + result.stderr


def role(name, **options):
    return {'ansible.builtin.include_role': {'name': name, **options}}


def verify(*conditions):
    return {'ansible.builtin.assert': {'that': list(conditions)}}


CHECK = role('software', tasks_from='check')


class SoftwareTests(unittest.TestCase):
    def test_lists_of_all_groups_are_combined(self):
        ok, output = play([CHECK, verify("software_wanted == ['docker', 'gimp', 'git', 'tor']")],
                          groups=('base', 'dev', 'design'), software_base=['git'], software_dev=['docker', 'git'],
                          software_design=['gimp'], software_host=['tor'])
        self.assertTrue(ok, output)

    def test_categories_are_read_at_any_depth(self):
        ok, output = play([CHECK, verify("software_wanted == ['alacritty', 'brave', 'gimp', 'thunar', 'tor']")],
                          groups=('base', 'design'),
                          software_base={'core': {'terminal': 'alacritty', 'file_manager': ['thunar']},
                                         'internet': {'browser': ['brave'], 'news_reader': 'none'}},
                          software_design={'media': {'editing_tools': {'image': 'gimp'}}},
                          software_host={'internet': {'browser': ['tor']}})
        self.assertTrue(ok, output)

    def test_example_inventory_uses_known_programs(self):
        result = subprocess.run(['ansible-playbook', '-i', 'inventory/example', 'playbooks/diagnostics/check.yml'],
                                env=dict(os.environ, ANSIBLE_BECOME_ASK_PASS='False'), capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_groups_the_machine_is_not_in_are_ignored(self):
        ok, output = play([CHECK, verify("software_wanted == ['git']")], software_base=['git'], software_dev=['docker'])
        self.assertTrue(ok, output)

    def test_dotfiles_follow_the_software(self):
        ok, output = play([CHECK, verify("software_dotfiles == ['bin/tmux', 'config/git', 'config/tmux']")],
                          software_base=['git', 'tmux', 'gimp'])
        self.assertTrue(ok, output)

    def test_mistakes_stop_the_run(self):
        for message, variables in {
            'Not in the software catalogue: gti': {'software_base': ['gti']},
            'software_base.core.terminal has no program name': {'software_base': {'core': {'terminal': None}}},
            'software_base.core.shell has no program name': {'software_base': {'core': {'shell': ''}}},
            'No software is listed for this machine': {'software_base': []},
            'Both wanted and in software_absent: git': {'software_base': ['git'], 'software_absent': ['git']},
        }.items():
            with self.subTest(message):
                ok, output = play([CHECK], **variables)
                self.assertFalse(ok)
                self.assertIn(message, output)


class CatalogueTests(unittest.TestCase):
    def test_the_page_with_all_programs_is_current(self):
        result = subprocess.run(['docs/draw', 'check'], capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_every_program_has_a_source(self):
        for name, program in CATALOGUE.items():
            with self.subTest(name):
                self.assertLessEqual(set(program), {'apt', 'repository', 'i386', 'flatpak', 'deb', 'file', 'user_groups', 'dotfiles'})
                self.assertTrue({'apt', 'flatpak', 'deb', 'file'} & set(program))
                self.assertIsInstance(program.get('apt', []), list)

    def test_repositories_and_downloads_are_verified(self):
        for name, program in CATALOGUE.items():
            with self.subTest(name):
                if 'repository' in program:
                    self.assertEqual(set(program['repository']), {'name', 'uris', 'suites', 'components', 'signed_by'})
                    self.assertIn('apt', program)
                if 'deb' in program:
                    self.assertEqual(set(program['deb']), {'package', 'url', 'checksum'})
                if 'file' in program:
                    self.assertLessEqual({'command', 'url', 'checksum'}, set(program['file']))
                    self.assertLessEqual(set(program['file']), {'command', 'url', 'checksum', 'member', 'title', 'icon'})
                for source in ('deb', 'file'):
                    if source in program:
                        self.assertRegex(program[source]['checksum'], r'^(sha256:[0-9a-f]{64}|sha512:[0-9a-f]{128})$')
                        self.assertTrue(program[source]['url'].startswith('https://'))


class FileTests(unittest.TestCase):
    """Really installs, upgrades and removes programs, in a temporary folder."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix='software-files-')
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def publish(self, version, *extra):
        """Two programs; the archive also holds the extra files."""
        single = self.root / 'single'
        single.write_text(f'#!/bin/sh\necho single {version}\n')
        archive = self.root / 'tool.zip'
        with zipfile.ZipFile(archive, 'w') as zipped:
            zipped.writestr('tool/tool.AppImage', f'#!/bin/sh\necho archive {version}\n')
            for name in extra:
                zipped.writestr(f'tool/{name}', version)

        def entry(command, path, **more):
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            return {'file': {'command': command, 'url': f'file://{path}', 'checksum': f'sha256:{digest}', **more}}
        return {'single': entry('single', single, title='Single Program'),
                'tool': entry('tool', archive, member='tool/tool.AppImage')}

    def run_files(self, catalogue, tasks='files', check=False, absent=()):
        folders = {f'software_{name}_dir': str(self.root / name) for name in ('file', 'link', 'menu')}
        (self.root / 'link').mkdir(exist_ok=True)
        return play([role('software', tasks_from=tasks)], check=check, extra={
            'software_catalogue': catalogue, 'software_programs': [] if absent else list(catalogue.values()),
            'software_absent': list(absent), **folders})

    def output(self, command):
        return subprocess.run([self.root / 'link' / command], capture_output=True, text=True).stdout.strip()

    def test_install_upgrade_and_remove(self):
        ok, output = self.run_files(self.publish('1.0'))
        self.assertTrue(ok, output)
        self.assertEqual((self.output('single'), self.output('tool')), ('single 1.0', 'archive 1.0'))
        self.assertIn('Name=Single Program', (self.root / 'menu/single.desktop').read_text())

        catalogue = self.publish('2.0')
        ok, output = self.run_files(catalogue)
        self.assertTrue(ok, output)
        self.assertEqual((self.output('single'), self.output('tool')), ('single 2.0', 'archive 2.0'))

        ok, output = self.run_files(catalogue)
        self.assertIn('changed=0', output)

        ok, output = self.run_files(catalogue, tasks='absent', absent=['single'])
        self.assertTrue(ok, output)
        self.assertFalse((self.root / 'file/single').exists() or (self.root / 'link/single').is_symlink()
                         or (self.root / 'menu/single.desktop').exists())
        self.assertEqual(self.output('tool'), 'archive 2.0')

    def files(self, command):
        folder = self.root / 'file' / command
        return sorted(str(path.relative_to(folder)) for path in folder.rglob('*') if path.is_file())

    def test_an_update_leaves_nothing_of_the_old_version(self):
        self.run_files(self.publish('1.0', 'old.lua', '.hidden'))
        self.assertEqual(self.files('tool'), ['archive', 'tool/.hidden', 'tool/old.lua', 'tool/tool.AppImage'])
        (self.root / 'file/tool/.stray').touch()
        (self.root / 'file/other').mkdir()
        (self.root / 'file/other/keep').touch()

        single = self.publish('1.0', 'old.lua', '.hidden')['single']
        catalogue = {**self.publish('2.0', 'new.lua'), 'single': single}
        (self.root / 'single').write_text('#!/bin/sh\necho single 1.0\n')
        (self.root / 'file/single/mine').touch()
        ok, output = self.run_files(catalogue)
        self.assertTrue(ok, output)
        self.assertEqual(self.output('tool'), 'archive 2.0')
        self.assertEqual(self.files('tool'), ['archive', 'tool/new.lua', 'tool/tool.AppImage'])
        # Programs without an update, and folders that are not ours, stay intact.
        self.assertEqual(self.files('single'), ['mine', 'program'])
        self.assertEqual(self.files('other'), ['keep'])

        ok, output = self.run_files(catalogue)
        self.assertIn('changed=0', output)

    def test_an_update_of_a_single_file_leaves_nothing_of_the_old_version(self):
        self.run_files(self.publish('1.0'))
        (self.root / 'file/single/old').mkdir()
        ok, output = self.run_files(self.publish('2.0'))
        self.assertTrue(ok, output)
        self.assertEqual(self.output('single'), 'single 2.0')
        self.assertEqual([path.name for path in (self.root / 'file/single').iterdir()], ['program'])

    def test_a_failed_update_keeps_the_installed_program(self):
        self.run_files(self.publish('1.0', 'old.lua'))
        before = self.files('tool'), self.files('single')
        catalogue = self.publish('2.0')
        for program in catalogue.values():
            program['file']['checksum'] = 'sha256:' + '0' * 64
        ok, output = self.run_files(catalogue)
        self.assertFalse(ok)
        self.assertEqual((self.files('tool'), self.files('single')), before)
        self.assertEqual((self.output('single'), self.output('tool')), ('single 1.0', 'archive 1.0'))

    def test_an_interrupted_update_is_repaired(self):
        catalogue = self.publish('1.0')
        self.run_files(catalogue)
        (self.root / 'file/tool/tool/tool.AppImage').unlink()
        ok, output = self.run_files(catalogue)
        self.assertTrue(ok, output)
        self.assertEqual(self.output('tool'), 'archive 1.0')

    def test_a_trial_run_of_an_update_changes_nothing(self):
        self.run_files(self.publish('1.0', 'old.lua'))
        before = self.files('tool')
        ok, output = self.run_files(self.publish('2.0'), check=True)
        self.assertTrue(ok, output)
        self.assertEqual(self.files('tool'), before)
        self.assertEqual(self.output('tool'), 'archive 1.0')

    def test_an_unsafe_folder_is_never_emptied(self):
        self.run_files(self.publish('1.0'))
        before = sorted(str(path) for path in self.root.rglob('*'))
        for command in ('', ' ', '.', '..', '/', '../file', 'a/b', 'Tool', 'tool\n', None):
            with self.subTest(command=command):
                catalogue = {'bad': {'file': {'command': command, 'url': f'file://{self.root}/single', 'checksum': 'sha256:0'}}}
                if command is None:
                    del catalogue['bad']['file']['command']
                ok, output = self.run_files(catalogue)
                self.assertFalse(ok)
                self.assertIn('file.command must be a plain lower-case name', output)
                self.assertEqual(sorted(str(path) for path in self.root.rglob('*')), before)
        for folder in ('', '/', '//', 'relative'):
            with self.subTest(folder=folder):
                ok, output = play([role('software', tasks_from='files')], check=False, extra={
                    'software_programs': list(self.publish('1.0').values()), 'software_file_dir': folder})
                self.assertFalse(ok)
                self.assertIn('software_file_dir an absolute path', output)

    def test_a_wrong_checksum_installs_nothing(self):
        catalogue = self.publish('1.0')
        catalogue['single']['file']['checksum'] = 'sha256:' + '0' * 64
        ok, output = self.run_files(catalogue)
        self.assertFalse(ok)
        self.assertFalse((self.root / 'link/single').is_symlink())

    def test_a_trial_run_changes_nothing(self):
        ok, output = self.run_files(self.publish('1.0'), check=True)
        self.assertTrue(ok, output)
        self.assertFalse((self.root / 'file').exists())

    def test_an_unsafe_command_name_stops_the_run(self):
        for command in ('', '../bin', 'a/b'):
            with self.subTest(command):
                ok, output = play([CHECK], software_base=['bad'], extra={'software_catalogue': {
                    'bad': {'file': {'command': command, 'url': 'x', 'checksum': 'x'}}}})
                self.assertFalse(ok)
                self.assertIn('file.command must be a plain lower-case name', output)


class UserTests(unittest.TestCase):
    def test_programs_add_their_groups(self):
        task = role('software', tasks_from='user')
        programs = [{'user_groups': ['daemon']}, {'user_groups': ['daemon', 'games']}, {'apt': ['git']}]
        ok, output = play([task], ansible_user='nobody', software_programs=programs)
        self.assertTrue(ok, output)
        self.assertIn('changed=1', output)
        ok, output = play([task], ansible_user='nobody', software_programs=[{'apt': ['git']}])
        self.assertIn('changed=0', output)


class DotfilesTests(unittest.TestCase):
    """The update of the dotfiles, on repositories in a temporary folder."""

    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix='dotfiles-test-')
        self.addCleanup(directory.cleanup)
        self.server, self.author, self.clone = (Path(directory.name) / name for name in ('server', 'author', 'clone'))
        self.git('init', '-q', '--bare', '-b', 'master', self.server)
        self.git('init', '-q', '-b', 'master', self.author)
        self.git('remote', 'add', 'origin', self.server, folder=self.author)
        self.publish('one')

    def git(self, *arguments, folder=None):
        options = ['-c', 'user.name=Test', '-c', 'user.email=test@example.org', '-c', 'commit.gpgsign=false']
        return subprocess.run(['git', *options, *map(str, arguments)], cwd=folder, check=True,
                              capture_output=True, text=True).stdout.strip()

    def commit(self, folder, text):
        (folder / 'file').write_text(text)
        self.git('add', 'file', folder=folder)
        self.git('commit', '-q', '-m', text, folder=folder)
        return self.git('rev-parse', 'HEAD', folder=folder)

    def publish(self, text):
        commit = self.commit(self.author, text)
        self.git('push', '-q', 'origin', 'master', folder=self.author)
        return commit

    def update(self, check=False):
        return play([role('dotfiles', tasks_from='clone')], check=check,
                    dotfiles_repo=str(self.server), dotfiles_dir=str(self.clone))

    def head(self, name='HEAD'):
        return self.git('rev-parse', name, folder=self.clone)

    def test_a_first_install_clones_and_later_runs_update(self):
        for text in ('two', 'three'):
            newest = self.publish(text)
            ok, output = self.update()
            self.assertTrue(ok, output)
            self.assertEqual(self.head(), newest)
        ok, output = self.update()
        self.assertTrue(ok, output)
        self.assertIn('changed=0', output)

    def test_unpushed_commits_stop_the_run(self):
        self.git('clone', '-q', self.server, self.clone)
        mine = self.commit(self.clone, 'mine')
        self.publish('two')
        for check in (True, False):
            ok, output = self.update(check)
            self.assertFalse(ok, output)
            self.assertIn('Push them first', output)
            self.assertEqual(self.head(), mine)

        # Also when another branch is open, because master is the one that is reset.
        self.git('switch', '-q', '-c', 'other', 'origin/master', folder=self.clone)
        ok, output = self.update()
        self.assertFalse(ok, output)
        self.assertEqual(self.head('master'), mine)

    def test_unpushed_commits_on_the_open_branch_stop_the_run(self):
        self.git('clone', '-q', self.server, self.clone)
        self.git('switch', '-q', '-c', 'other', folder=self.clone)
        self.commit(self.clone, 'mine')
        ok, output = self.update()
        self.assertFalse(ok, output)
        self.assertIn('Push them first', output)

    def test_local_changes_stay(self):
        self.git('clone', '-q', self.server, self.clone)
        before = self.head()
        (self.clone / 'file').write_text('edited')
        self.publish('two')
        ok, output = self.update()
        self.assertTrue(ok, output)
        self.assertEqual(self.head(), before)
        self.assertEqual((self.clone / 'file').read_text(), 'edited')


class SecretsTests(unittest.TestCase):
    """The private files of the dotfiles, in a temporary home folder."""

    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix='secrets-test-')
        self.addCleanup(directory.cleanup)
        self.home = Path(directory.name)
        self.folder = self.home / '.config/secrets'

    def write(self, check=False, **variables):
        return play([role('dotfiles', tasks_from='secrets')], check=check, dotfiles_home=str(self.home), **variables)

    def test_the_listed_files_are_written_once_and_others_stay(self):
        self.folder.mkdir(parents=True, mode=0o755)
        (self.folder / 'mine.env').write_text('mine')
        secrets = [{'name': 'git', 'content': '[user]\n\temail = made-up-secret\n'}, {'name': 'rofi-links', 'content': 'lan | Made up\n'}]
        ok, output = self.write(vault_dotfiles_secrets=secrets)
        self.assertTrue(ok, output)
        self.assertNotIn('made-up-secret', output)
        self.assertEqual({path.name: path.read_text() for path in self.folder.iterdir()},
                         {'mine.env': 'mine', **{file['name']: file['content'] for file in secrets}})
        self.assertEqual(self.folder.stat().st_mode & 0o777, 0o700)
        self.assertEqual((self.folder / 'git').stat().st_mode & 0o777, 0o600)
        ok, output = self.write(vault_dotfiles_secrets=secrets)
        self.assertTrue(ok, output)
        self.assertIn('changed=0', output)

    def test_a_trial_run_changes_nothing(self):
        ok, output = self.write(check=True, vault_dotfiles_secrets=[{'name': 'git', 'content': 'x'}])
        self.assertTrue(ok, output)
        self.assertEqual(list(self.home.iterdir()), [])

    def test_without_secrets_nothing_is_created(self):
        ok, output = self.write()
        self.assertTrue(ok, output)
        self.assertEqual(list(self.home.iterdir()), [])

    def test_a_name_outside_the_folder_stops_the_run(self):
        for name in ('../git', 'a/b', '', '.git', '/etc/x'):
            with self.subTest(name):
                ok, output = self.write(vault_dotfiles_secrets=[{'name': name, 'content': 'made-up-secret'}])
                self.assertFalse(ok)
                self.assertIn('must be a plain lower-case file name', output)
                self.assertNotIn('made-up-secret', output)
                self.assertEqual(list(self.home.iterdir()), [])


class SettingsTests(unittest.TestCase):
    def test_shared_and_host_settings_merge(self):
        ok, output = play([role('inventory_config'), verify(
            "system.hostname == 'test-machine'", "system.timezone == 'Europe/Brussels'",
            "security.firewall.allowed_ports == ['ssh']")],
            system_defaults={'timezone': 'Europe/Brussels'}, system={'hostname': 'test-machine'},
            security_defaults={'firewall': {'enable': False, 'allowed_ports': ['ssh']}})
        self.assertTrue(ok, output)

    def test_roles_do_not_hide_the_shared_security_settings(self):
        hiding = [path for path in (ROOT / 'roles/system').glob('*/defaults/main.yml')
                  if 'security' in (yaml.safe_load(path.read_text()) or {})]
        self.assertEqual(hiding, [])

    def test_network_host_list_replaces_shared_dns(self):
        ok, output = play([role('network'), verify('network_settings.dns_servers == []')],
                          network_defaults={'dns_servers': ['192.0.2.53']}, network={'dns_servers': []})
        self.assertTrue(ok, output)

    def test_network_defaults_survive_partial_host_override(self):
        ok, output = play([role('network'), verify(
            "network_settings.gateway == '192.0.2.1'", "network_settings.dns_servers == ['192.0.2.53']",
            "network_settings.manager == 'unmanaged'")],
            network_defaults={'gateway': '192.0.2.1', 'dns_servers': ['192.0.2.53']}, network={'interface': 'enp1s0'})
        self.assertTrue(ok, output)
        self.assertIn('changed=0', output)

    def test_static_configuration_requires_complete_settings(self):
        ok, output = play([role('network')], network_configure_static_ip=True, network={})
        self.assertFalse(ok)
        self.assertIn('the old networking flags are retired', output)

    def test_invalid_network_types_fail(self):
        for network in ({'dns_servers': '192.0.2.53'}, {'manager': 'other'}, {'nfs': {}}):
            with self.subTest(network):
                self.assertFalse(play([role('network')], network=network)[0])

    def test_a_backup_that_would_do_nothing_stops_the_run(self):
        ok, output = play([role('proxmox_backup')], backup=[{'type': 'directory', 'tool': 'rsync'}])
        self.assertFalse(ok)
        self.assertIn('backup takes one job', output)

    def test_unknown_fonts_and_themes_stop_the_run(self):
        self.assertIn('Not in the font catalogue: nope', play([role('fonts')], fonts=['nope'])[1])
        self.assertIn('Not in the theme catalogue: gtk: nope', play([role('themes')], themes={'gtk': 'nope'})[1])

    def test_nothing_is_set_up_without_settings(self):
        for name in ('storage', 'remote_desktop', 'proxmox_backup', 'themes', 'network'):
            with self.subTest(name):
                ok, output = play([role(name)])
                self.assertTrue(ok, output)
                self.assertIn('changed=0', output)


if __name__ == '__main__':
    unittest.main()
