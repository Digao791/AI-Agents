"""Reject changes outside explicitly authorized paths."""
import argparse
from pathlib import Path
import re
import subprocess
from collect_changes import collect, git


def matches(path, pattern):
    # Glob semantics: * stays within a directory; ** crosses directories.
    regex = ''
    i = 0
    while i < len(pattern):
        if pattern[i:i+3] == '**/':
            regex += '(?:.*/)?'; i += 3
        elif pattern[i:i+2] == '**':
            regex += '.*'; i += 2
        elif pattern[i] == '*':
            regex += '[^/]*'; i += 1
        elif pattern[i] == '?':
            regex += '[^/]'; i += 1
        else:
            regex += re.escape(pattern[i]); i += 1
    return re.fullmatch(regex, path) is not None


# Language-agnostic locations and names used by test files.
TEST_PATTERNS = [
    '**/test/**', '**/tests/**', '**/__tests__/**', '**/spec/**',
    '**/*_tests/**',
    '**/*Test.*', '**/*Tests.*', '**/*_test.*', '**/test_*.*',
    '**/*.test.*', '**/*.spec.*',
]


def only_additions(root, baseline, name):
    # numstat prints "added<TAB>deleted<TAB>path"; binary files print "-".
    out = git(root, 'diff', '--numstat', '--no-renames', baseline, '--', name).decode().split('\t')
    return len(out) >= 2 and out[1] == '0'


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--project-dir', type=Path, required=True)
    p.add_argument('--baseline', default='HEAD')
    p.add_argument('--allow', action='append', default=[])
    p.add_argument('--add-only', action='store_true')
    p.add_argument('--tests-only', action='store_true',
                   help='Allow new test files and additions to existing test files')
    a = p.parse_args()
    if a.tests_only:
        a.allow += TEST_PATTERNS
    if not a.allow:
        p.error('--allow or --tests-only is required')
    try:
        root = a.project_dir.resolve()
        report = collect(root, a.baseline)
        if git(root, 'rev-parse', 'HEAD').decode().strip() != report['baseline']:
            raise ValueError('HEAD changed since baseline')
        if git(root, 'diff', '--cached', '--name-only', '-z'):
            raise ValueError('Unexpected staged changes')
        rejected = []
        for c in report['changes']:
            name, status = c['path'], c['status']
            path = root/name
            protected = any(part.lower() in {'.git', '.github', '.env', '.gitmodules', '.gitattributes'} or part.lower().startswith('.env.') for part in Path(name).parts)
            safe = path.resolve().is_relative_to(root) and not any(x.is_symlink() for x in [path, *path.parents] if x != root and x.is_relative_to(root))
            if protected or not safe or status not in ({'A'} if a.add_only else {'A','M'}) or not any(matches(name, pat) for pat in a.allow) or not path.is_file() or path.stat().st_nlink != 1 or path.stat().st_mode & 0o111:
                rejected.append(name)
            elif a.tests_only and status == 'M' and not only_additions(root, report['baseline'], name):
                rejected.append(name)
        if rejected:
            p.exit(1, 'Unauthorized changes:\n'+'\n'.join(repr(x) for x in rejected)+'\n')
        print(f'Accepted {len(report["changes"])} change(s).')
    except (OSError, ValueError, subprocess.SubprocessError) as e:
        p.exit(1, f'Validation failed: {e}\n')

if __name__ == '__main__':
    main()
