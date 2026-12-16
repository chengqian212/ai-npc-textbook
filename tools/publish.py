"""Check and publish 教材 itself, the only source tree and Git working directory.

prepare/check are offline. publish commits and pushes; verify reads origin.
No command creates a second working copy or downloads over local edits.
"""
from pathlib import Path
import argparse
import ast
import hashlib
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from urllib.parse import unquote, urlsplit

REPO = Path(__file__).resolve().parents[1]
BASE = 'https://github.com/chengqian212/ai-npc-textbook'
TEXT_SUFFIXES = {'.md', '.json', '.ipynb', '.py', '.js', '.cjs', '.css', '.html'}


def git(*args):
    return subprocess.check_output(['git', '-C', str(REPO), *args], stderr=subprocess.PIPE)


def manifest():
    names = git('ls-files', '--cached', '--others', '--exclude-standard', '-z').decode('utf-8').split('\0')
    return {name: REPO / name for name in sorted(set(names))
            if name and (REPO / name).is_file()}


def linked_path(link, source):
    url = urlsplit(link)
    if url.scheme in ('http', 'https'):
        prefixes = {
            'github.com': '/chengqian212/ai-npc-textbook/blob/main/',
            'raw.githubusercontent.com': '/chengqian212/ai-npc-textbook/main/',
            'chengqian212.github.io': '/ai-npc-textbook/',
        }
        prefix = prefixes.get(url.netloc)
        if url.netloc == 'github.com' and url.path.startswith('/chengqian212/ai-npc-textbook/tree/main/'):
            prefix = '/chengqian212/ai-npc-textbook/tree/main/'
        if prefix and url.path.startswith(prefix):
            return REPO / unquote(url.path[len(prefix):])
        return None
    if url.scheme or not url.path:
        return None
    return source.parent / unquote(url.path)


def validate(inputs):
    for name, path in inputs.items():
        if path.suffix == '.py':
            ast.parse(path.read_text(encoding='utf-8-sig'), filename=name)
        if path.suffix in ('.json', '.ipynb'):
            data = json.loads(path.read_text(encoding='utf-8'))
            if path.suffix == '.ipynb':
                assert data['nbformat'] == 4 and isinstance(data['cells'], list), name
        if path.suffix not in ('.md', '.ipynb') or '维护' in path.relative_to(REPO).parts:
            continue
        if path.suffix == '.ipynb':
            text = '\n'.join(''.join(c['source']) for c in data['cells'] if c['cell_type'] == 'markdown')
        else:
            text = path.read_text(encoding='utf-8')
        for link in re.findall(r'!?\[[^\]]*\]\(([^)]+)\)', text):
            target = linked_path(link, path)
            if target is not None:
                assert target.exists(), f'Broken course link in {name}: {link}'
                assert target.resolve().is_relative_to(REPO.resolve()), f'Link leaves repository: {name}: {link}'


def check(committed=False):
    inputs = manifest()
    validate(inputs)
    if committed:
        for name, path in inputs.items():
            assert git('show', 'HEAD:' + name) == path.read_bytes(), f'Uncommitted file: {name}'
    print(f'Checked {len(inputs)} files in the single textbook repository.', flush=True)
    return inputs


def prepare():
    inputs = check()
    for name, path in inputs.items():
        if path.suffix in TEXT_SUFFIXES or name in ('.gitattributes', '.gitignore'):
            data = path.read_bytes()
            if b'\r\n' in data:
                path.write_bytes(data.replace(b'\r\n', b'\n'))
    print('Ready to commit directly; no mirror or delivery copy created.', flush=True)


def verify():
    assert not git('status', '--porcelain').strip(), 'Repository has uncommitted changes'
    inputs = check(committed=True)
    head = git('rev-parse', 'HEAD').decode().strip()
    remote = git('ls-remote', 'origin', 'refs/heads/main').decode().split()[0]
    assert head == remote, f'GitHub main differs: local {head}, remote {remote}'
    record = {
        'verified_at': datetime.now(timezone.utc).isoformat(),
        'repository': BASE, 'branch': 'main', 'commit': head,
        'status': 'single_worktree_and_github_match',
        'method': 'Every versioned file matches HEAD byte for byte; live origin main matches HEAD',
        'pages': 'Not checked by this command; GitHub Pages builds asynchronously.',
        'files': {name: hashlib.sha256(path.read_bytes()).hexdigest() for name, path in inputs.items()},
    }
    report_path = REPO / '维护/同步验收.json'
    report_path.parent.mkdir(exist_ok=True)
    report_path.write_bytes((json.dumps(record, ensure_ascii=False, indent=2) + '\n').encode('utf-8'))
    print(f'GitHub main verified: {head}', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('prepare', 'check', 'verify', 'publish'))
    parser.add_argument('--message', default='Update textbook')
    args = parser.parse_args()
    assert (REPO / '.git').exists(), f'Existing Git history required: {REPO}'
    if args.action == 'prepare':
        prepare()
    elif args.action == 'check':
        check()
    elif args.action == 'verify':
        verify()
    else:
        assert git('symbolic-ref', '--short', 'HEAD').decode().strip() == 'main', 'Publish from main only'
        git('fetch', 'origin', 'main')
        # Never overwrite remote work or merge conflicts automatically.
        git('merge-base', '--is-ancestor', 'origin/main', 'HEAD')
        prepare()
        git('add', '-A', '--', '.')
        if git('diff', '--cached', '--name-only').strip():
            git('commit', '-m', args.message)
        git('push', 'origin', 'HEAD:main')
        verify()


if __name__ == '__main__':
    try:
        main()
    except (AssertionError, RuntimeError, SyntaxError, ValueError, subprocess.CalledProcessError) as exc:
        print(f'Stopped: {exc}', file=sys.stderr)
        if isinstance(exc, subprocess.CalledProcessError) and exc.stderr:
            print(exc.stderr.decode('utf-8', errors='replace'), file=sys.stderr)
        sys.exit(1)
