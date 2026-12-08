"""Read and validate the test catalog written by the Test Reporter agent."""
import argparse
import json
from pathlib import Path
import re
import shutil

CATALOG = Path('.ai-agents/test-report.json')
TYPES = {'unit', 'integration', 'functional', 'e2e'}
PRIORITIES = {'high', 'medium', 'low'}
MAX_BYTES = 2 * 1024 * 1024
MAX_TESTS = 3000


def text(data, key, required=True, limit=500, multiline=False):
    value = data.get(key)
    if (value is None or value == '') and not required:
        return ''
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise ValueError(f'Invalid "{key}"')
    if not multiline and ('\n' in value or '\r' in value):
        raise ValueError(f'"{key}" must be a single line')
    return value.strip()


def relative(root, value, key):
    if not value:
        return ''
    path = (root / value).resolve()
    if not path.is_relative_to(root):
        raise ValueError(f'"{key}" must stay inside the repository')
    return str(path.relative_to(root)) or '.'


def strings(data, key, limit=300, count=50):
    value = data.get(key, [])
    if not isinstance(value, list) or len(value) > count:
        raise ValueError(f'"{key}" must be a list of at most {count} items')
    out = []
    for v in value:
        if not isinstance(v, str) or not v.strip() or len(v) > limit:
            raise ValueError(f'Invalid item in "{key}"')
        out.append(v.strip())
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--project-dir', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--github-output', type=Path, default=None)
    p.add_argument('--keep', action='store_true', help='Do not delete .ai-agents (local testing).')
    a = p.parse_args()
    root = a.project_dir.resolve()
    source = root / CATALOG
    try:
        if not source.is_file() or source.is_symlink():
            raise ValueError(f'{CATALOG} was not created by the agent')
        if source.stat().st_size > MAX_BYTES:
            raise ValueError('Catalog too large')
        data = json.loads(source.read_text(encoding='utf-8'))
        if not isinstance(data, dict):
            raise ValueError('Catalog must be a JSON object')

        modules = []
        for i, m in enumerate(data.get('modules') or []):
            if not isinstance(m, dict):
                raise ValueError(f'modules[{i}] must be an object')
            modules.append({
                'id': text(m, 'id', limit=80),
                'description': text(m, 'description', required=False, limit=160),
                'sources': [relative(root, s, f'modules[{i}].sources') for s in strings(m, 'sources', count=200)],
            })
        ids = {m['id'] for m in modules}
        if len(ids) != len(modules):
            raise ValueError('Module ids must be unique')

        raw_tests = data.get('tests')
        if not isinstance(raw_tests, list) or len(raw_tests) > MAX_TESTS:
            raise ValueError(f'"tests" must be a list of at most {MAX_TESTS} items')
        tests, warnings = [], []
        for i, t in enumerate(raw_tests):
            if not isinstance(t, dict):
                raise ValueError(f'tests[{i}] must be an object')
            kind = text(t, 'type', limit=20)
            if kind not in TYPES:
                raise ValueError(f'tests[{i}].type must be one of {sorted(TYPES)}')
            mods = strings(t, 'modules', limit=80, count=30)
            unknown = [m for m in mods if m not in ids]
            if unknown:
                raise ValueError(f'tests[{i}] references unknown modules {unknown}')
            file = relative(root, text(t, 'file', limit=300), f'tests[{i}].file')
            if not (root / file).is_file():
                warnings.append(f'tests[{i}].file does not exist: {file}')
            line = t.get('line')
            if line is not None and (not isinstance(line, int) or line < 1):
                raise ValueError(f'tests[{i}].line must be a positive integer')
            tests.append({
                'name': text(t, 'name', limit=200),
                'runnerName': text(t, 'runnerName', required=False, limit=300),
                'type': kind,
                'area': text(t, 'area', required=False, limit=80),
                'modules': mods,
                'file': file,
                'line': line,
                'covers': text(t, 'covers', limit=400),
                'steps': strings(t, 'steps', limit=300, count=12),
            })

        gaps = []
        for i, g in enumerate(data.get('gaps') or []):
            if not isinstance(g, dict):
                raise ValueError(f'gaps[{i}] must be an object')
            pri = text(g, 'priority', limit=10)
            if pri not in PRIORITIES:
                raise ValueError(f'gaps[{i}].priority must be one of {sorted(PRIORITIES)}')
            gaps.append({'priority': pri, 'title': text(g, 'title', limit=160),
                         'detail': text(g, 'detail', limit=600)})
        if len(gaps) > 20:
            raise ValueError('At most 20 gaps')

        command = text(data, 'testCommand')
        workdir = relative(root, text(data, 'workingDirectory', required=False) or '.', 'workingDirectory')
        # testCommand runs inside workingDirectory. Agents often repeat the
        # directory as "cd <dir> && ...", which then fails; drop that prefix.
        m = re.match(r'^\s*cd\s+(\S+)\s*&&\s*(.+)$', command)
        if m and workdir != '.' and relative(root, m.group(1), 'testCommand') == workdir:
            warnings.append(f'Removed "cd {m.group(1)} &&" from testCommand: it already runs in {workdir}')
            command = m.group(2).strip()

        catalog = {
            'language': text(data, 'language'),
            'framework': text(data, 'framework'),
            'buildTool': text(data, 'buildTool', required=False),
            'testCommand': command,
            'workingDirectory': workdir,
            'reports': relative(root, text(data, 'reports', required=False), 'reports'),
            'modules': modules,
            'tests': tests,
            'gaps': gaps,
        }
        a.output.parent.mkdir(parents=True, exist_ok=True)
        a.output.write_text(json.dumps(catalog, indent=2, ensure_ascii=False), encoding='utf-8')
        if a.github_output:
            with a.github_output.open('a', encoding='utf-8') as f:
                for key in ('testCommand', 'workingDirectory', 'reports'):
                    f.write(f'{key}={catalog[key]}\n')
        for w in warnings:
            print(f'::warning::{w}')
        print(f'Catalog accepted: {len(tests)} tests, {len(modules)} modules, {len(gaps)} gaps.')
    except (OSError, ValueError) as e:
        p.exit(1, f'Catalog rejected: {e}\n')
    finally:
        if not a.keep:
            # The catalog is workflow metadata, never left in the workspace.
            shutil.rmtree(root / CATALOG.parent, ignore_errors=True)


if __name__ == '__main__':
    main()
