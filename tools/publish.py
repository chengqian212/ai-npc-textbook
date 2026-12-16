"""Check and publish 教材 itself, the only source tree and Git working directory.

prepare generates each chapter's requested three-file delivery directory.
check is offline; publish commits and pushes; verify reads origin.
There is one Git working tree, with classified primary sources and generated copies.
"""
from pathlib import Path
import argparse
import ast
import hashlib
import json
import re
import shutil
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
        links = re.findall(r'!?\[[^\]]*\]\(([^)]+)\)', text)
        # Historical photo pairs use HTML img elements inside notebook Markdown.
        links += re.findall(r'''(?:src|href)\s*=\s*["']([^"']+)["']''', text, flags=re.I)
        for link in links:
            target = linked_path(link, path)
            if target is not None:
                assert target.exists(), f'Broken course link in {name}: {link}'
                assert target.resolve().is_relative_to(REPO.resolve()), f'Link leaves repository: {name}: {link}'


def package_plans():
    plans = []
    for chapter in sorted(REPO.glob('chapter[0-9][0-9]')):
        notebooks = list((chapter / 'Notebook').glob('*.ipynb'))
        works = list((chapter / 'NPC实验').glob('*.html'))
        assert len(notebooks) == len(works) == 1, f'Expected one main notebook and one complete HTML: {chapter.name}'
        guide = chapter / '教学文档/使用说明.md'
        assert guide.is_file(), f'Missing primary guide: {guide}'
        package = chapter / ('人工智能简史-' + chapter.name[-2:])
        files = {p.name: p for p in [notebooks[0], works[0], guide]}
        plans.append((package, files))
    assert plans, 'No chapters found'
    return plans


def check_packages():
    for package, files in package_plans():
        assert package.is_dir(), f'Run prepare to generate {package.name}'
        assert {p.name for p in package.iterdir()} == set(files), f'Expected exactly three delivery files: {package}'
        for name, source in files.items():
            assert (package / name).is_file() and (package / name).read_bytes() == source.read_bytes(), f'Stale delivery copy; run prepare: {package.name}/{name}'


def generate_packages():
    plans = package_plans()
    # Inspect all destinations before changing any; preserve independent edits.
    for package, files in plans:
        if package.exists():
            assert package.is_dir() and {p.name for p in package.iterdir()} <= set(files), f'Unexpected delivery content: {package}'
        for name, source in files.items():
            target = package / name
            if not target.exists() or target.read_bytes() == source.read_bytes():
                continue
            key = target.relative_to(REPO).as_posix()
            try:
                committed = git('show', 'HEAD:' + key)
            except subprocess.CalledProcessError:
                raise RuntimeError(f'Untracked delivery file differs from primary source: {key}')
            assert target.read_bytes().replace(b'\r\n', b'\n') == committed.replace(b'\r\n', b'\n'), f'Independent delivery edit; merge into primary source first: {key}'
    for package, files in plans:
        package.mkdir(exist_ok=True)
        for name, source in files.items():
            target = package / name
            if not target.exists() or target.read_bytes() != source.read_bytes():
                shutil.copyfile(source, target)


def check(committed=False):
    inputs = manifest()
    validate(inputs)
    check_packages()
    if committed:
        for name, path in inputs.items():
            assert git('show', 'HEAD:' + name) == path.read_bytes(), f'Uncommitted file: {name}'
    print(f'Checked {len(inputs)} files in the single textbook repository.', flush=True)
    return inputs


def prepare():
    inputs = manifest()
    for name, path in inputs.items():
        if path.suffix in TEXT_SUFFIXES or name in ('.gitattributes', '.gitignore'):
            data = path.read_bytes()
            if b'\r\n' in data:
                path.write_bytes(data.replace(b'\r\n', b'\n'))
    generate_packages()
    check()
    print('Ready: three delivery files per chapter match the classified primary sources.', flush=True)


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
