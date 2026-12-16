"""Publish the single 教材 source tree to the existing GitHub repository.

prepare/check are offline. verify reads origin; publish commits and pushes.
No command downloads remote files over the master source.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from urllib.parse import quote

SOURCE = Path(__file__).resolve().parents[1]
if SOURCE.name != '教材':
    # The copy in Git仓库/tools is versioned for recovery, not a second master.
    SOURCE = SOURCE.parent / '教材'
REPO = SOURCE.parent / 'Git仓库'
BASE = 'https://github.com/chengqian212/ai-npc-textbook'


def git(*args):
    return subprocess.check_output(['git', '-C', str(REPO), *args], stderr=subprocess.PIPE)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def manifest():
    """Explicit public inputs; no maintenance logs, test exports or old packages."""
    result = {}
    for name in ('README.md', '课程大纲.md', '编写约定.md'):
        result[name] = SOURCE / name
    for number in (1, 2, 3):
        chapter = SOURCE / f'第{number:02}章'
        prefix = f'chapter{number:02}/'
        for folder in ('Notebook', 'NPC实验', '教学文档', '图片'):
            for path in sorted((chapter / folder).iterdir()):
                if not path.is_file() or path.name == 'README.md':
                    continue
                if path.suffix.lower() not in ('.md', '.ipynb', '.html', '.py', '.json', '.png', '.jpg', '.jpeg', '.svg'):
                    continue
                key = prefix + path.name
                if key in result:
                    raise RuntimeError(f'Duplicate public path: {key}')
                result[key] = path
        result[prefix + 'README.md'] = chapter / 'README.md'
        result[prefix + '小镇设定.json'] = SOURCE / '公共素材/小镇设定.json'
    result['tools/publish.py'] = SOURCE / '维护/publish.py'
    result['tools/同步说明.md'] = SOURCE / '维护/同步说明.md'
    result['.gitattributes'] = SOURCE / '维护/发布属性.gitattributes'
    for key, path in result.items():
        if not path.is_file():
            raise RuntimeError(f'Missing source for {key}: {path}')
    return result


def validate(inputs):
    reverse = {p.resolve(): key for key, p in inputs.items()}
    for key, path in inputs.items():
        if path.suffix in ('.json', '.ipynb'):
            data = json.loads(path.read_text(encoding='utf-8'))
            if path.suffix == '.ipynb':
                assert data['nbformat'] == 4 and isinstance(data['cells'], list), key
        if path.suffix not in ('.md', '.ipynb'):
            continue
        if path.suffix == '.ipynb':
            text = '\n'.join(''.join(c['source']) for c in data['cells'] if c['cell_type'] == 'markdown')
        else:
            text = path.read_text(encoding='utf-8')
        if key.startswith('tools/'):
            continue
        for link in re.findall(r'!?\[[^\]]*\]\(([^)]+)\)', text):
            link = link.split('#', 1)[0]
            if not link or link.startswith(('https:', 'http:', 'mailto:', 'data:', 'attachment:')):
                continue
            target = (path.parent / link).resolve()
            # Public documents must retain valid paths in the flat chapter layout.
            public_target = (REPO / Path(key).parent / link).resolve()
            expected = reverse.get(target)
            if expected is None or public_target != (REPO / expected).resolve():
                raise RuntimeError(f'Public link needs an online URL: {key}: {link}')


def prepare():
    inputs = manifest()
    validate(inputs)
    # Check all files first, so a conflicting independent edit never gets overwritten.
    for key, path in inputs.items():
        target = REPO / key
        if not target.exists() or target.read_bytes() == path.read_bytes():
            continue
        try:
            committed = git('show', 'HEAD:' + key)
        except subprocess.CalledProcessError:
            raise RuntimeError(f'Untracked repository file conflicts with master: {key}')
        if target.read_bytes().replace(b'\r\n', b'\n') != committed.replace(b'\r\n', b'\n'):
            raise RuntimeError(f'Independent repository edit; reconcile into 教材 first: {key}')
    for key, path in inputs.items():
        target = REPO / key
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists() or target.read_bytes() != path.read_bytes():
            shutil.copyfile(path, target)
    check(inputs)
    return inputs


def check(inputs=None, committed=False):
    inputs = inputs or manifest()
    validate(inputs)
    for key, path in inputs.items():
        data = path.read_bytes()
        assert (REPO / key).read_bytes() == data, f'Master/repository mismatch: {key}'
        if committed:
            assert git('show', 'HEAD:' + key) == data, f'Uncommitted source: {key}'
    print(f'Checked {len(inputs)} public files against 教材.', flush=True)
    return inputs


def verify():
    inputs = check(committed=True)
    head = git('rev-parse', 'HEAD').decode().strip()
    remote = git('ls-remote', 'origin', 'refs/heads/main').decode().split()[0]
    assert head == remote, f'GitHub main differs: local {head}, remote {remote}'
    assert not git('status', '--porcelain').strip(), 'Repository has uncommitted changes'
    record = {
        'verified_at': datetime.now(timezone.utc).isoformat(),
        'repository': BASE, 'branch': 'main', 'commit': head,
        'status': 'source_repository_and_github_match',
        'method': 'Exact source/worktree/HEAD bytes and live origin main commit comparison',
        'pages': 'Not checked by this command; GitHub Pages builds asynchronously.',
        'files': {key: {'source': str(path.relative_to(SOURCE)), 'sha256': sha(path.read_bytes())}
                  for key, path in sorted(inputs.items())},
    }
    (SOURCE / '维护/同步验收.json').write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'GitHub main verified: {head}', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('prepare', 'check', 'verify', 'publish'))
    parser.add_argument('--message', default='Sync textbook from the single local master')
    args = parser.parse_args()
    if not (REPO / '.git').exists():
        raise RuntimeError(f'Existing repository required: {REPO}')
    if args.action == 'prepare':
        prepare()
    elif args.action == 'check':
        check()
    elif args.action == 'verify':
        verify()
    else:
        assert git('symbolic-ref', '--short', 'HEAD').decode().strip() == 'main', 'Publish from main only'
        git('fetch', 'origin', 'main')
        # Do not merge or overwrite remote work automatically.
        git('merge-base', '--is-ancestor', 'origin/main', 'HEAD')
        inputs = prepare()
        allowed = set(inputs)
        changes = git('status', '--porcelain', '-z', '--untracked-files=all').decode('utf-8').split('\0')
        assert all(row[3:] in allowed for row in changes if row), 'Unexpected repository changes; inspect before publishing'
        git('add', '--', *inputs)
        if git('diff', '--cached', '--name-only').strip():
            git('commit', '-m', args.message)
        git('push', 'origin', 'HEAD:main')
        verify()


if __name__ == '__main__':
    try:
        main()
    except (AssertionError, RuntimeError, subprocess.CalledProcessError) as exc:
        print(f'Stopped: {exc}', file=sys.stderr)
        if isinstance(exc, subprocess.CalledProcessError) and exc.stderr:
            print(exc.stderr.decode('utf-8', errors='replace'), file=sys.stderr)
        sys.exit(1)
