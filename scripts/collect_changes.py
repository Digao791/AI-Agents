"""Collect tracked and untracked Git changes against a baseline."""
import argparse
import json
from pathlib import Path
import subprocess


def git(root, *args):
    return subprocess.run(['git', '-C', str(root), *args], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60).stdout


def collect(root, baseline='HEAD'):
    root = Path(root).resolve()
    if Path(git(root, 'rev-parse', '--show-toplevel').decode().strip()).resolve() != root:
        raise ValueError('Project directory must be the Git root')
    sha = git(root, 'rev-parse', '--verify', '--end-of-options', baseline+'^{commit}').decode().strip()
    raw = git(root, 'diff', '--name-status', '--no-renames', '-z', sha, '--').decode('utf-8').split('\0')
    fields = raw[:-1]
    changes = [{'status': fields[i], 'path': fields[i+1]} for i in range(0, len(fields), 2)]
    for path in git(root, 'ls-files', '--others', '--exclude-standard', '-z').decode('utf-8').split('\0'):
        if path:
            changes.append({'status': 'A', 'path': path})
    return {'baseline': sha, 'changes': sorted(changes, key=lambda c: c['path'])}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--project-dir', type=Path, required=True)
    p.add_argument('--baseline', default='HEAD')
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--diff', action='store_true', help='Include tracked diff and new text file contents')
    a = p.parse_args()
    try:
        report = collect(a.project_dir, a.baseline)
        if a.diff:
            diff = git(a.project_dir, 'diff', '--no-ext-diff', '--no-textconv', report['baseline'], '--').decode('utf-8', errors='replace')
            new = {}
            tracked = set(git(a.project_dir, 'ls-files', '-z').decode().split('\0'))
            for c in report['changes']:
                path = a.project_dir/c['path']
                if c['status'] == 'A' and c['path'] not in tracked and path.is_file() and not path.is_symlink() and path.resolve().is_relative_to(a.project_dir.resolve()) and path.stat().st_size <= 65536:
                    try:
                        new[c['path']] = path.read_text(encoding='utf-8')
                    except UnicodeError:
                        pass
            report.update(diff=diff, untrackedText=new)
        a.output.parent.mkdir(parents=True, exist_ok=True)
        with a.output.open('x', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
    except (OSError, ValueError, subprocess.SubprocessError) as e:
        p.exit(1, f'Change collection failed: {e}\n')

if __name__ == '__main__':
    main()
