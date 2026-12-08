"""Merge the agent's catalog, the run's results and coverage into test-report.json.

Everything that is measured (status, duration, failure message, coverage)
comes from the run. The agent only supplies descriptions, modules and gaps.
"""
import argparse
from datetime import datetime, timezone
import fnmatch
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET



def key(s):
    return re.sub(r'\s+', ' ', (s or '').strip().lower())


def keys_of_case(c):
    name = c['name']
    out = {key(name)}
    for sep in (' : ', '::', '.', '/'):
        if sep in name:
            out.add(key(name.rsplit(sep, 1)[1]))
    if c.get('suite'):
        out.add(key(f"{c['suite']}.{name}"))
    return out


def match(tests, cases):
    """Attach each catalog test to at most one result, by runnerName then name."""
    index = {}
    for i, c in enumerate(cases):
        for k in keys_of_case(c):
            index.setdefault(k, []).append(i)
    used = set()
    pairs = {}
    for field in ('runnerName', 'name'):
        for ti, t in enumerate(tests):
            if ti in pairs or not t.get(field):
                continue
            for ci in index.get(key(t[field]), []):
                if ci not in used:
                    pairs[ti] = ci
                    used.add(ci)
                    break
    return pairs, used


def coverage_lines(path):
    """Return {file: (covered, total)} from Cobertura XML or lcov."""
    files = {}
    text = path.read_text(encoding='utf-8', errors='replace')
    if text.lstrip().startswith('<'):
        root = ET.fromstring(text)
        for cls in root.iter('class'):
            name = cls.get('filename', '')
            lines = cls.findall('./lines/line')
            cov = sum(1 for ln in lines if int(ln.get('hits', '0') or 0) > 0)
            c, t = files.get(name, (0, 0))
            files[name] = (c + cov, t + len(lines))
    else:
        current = None
        for line in text.splitlines():
            if line.startswith('SF:'):
                current = line[3:].strip()
                files.setdefault(current, (0, 0))
            elif line.startswith('DA:') and current:
                hits = line[3:].split(',')[1] if ',' in line else '0'
                c, t = files[current]
                files[current] = (c + (1 if int(float(hits or 0)) > 0 else 0), t + 1)
            elif line.startswith('end_of_record'):
                current = None
    return files


def belongs(file, sources):
    f = file.replace('\\', '/')
    for s in sources:
        if any(ch in s for ch in '*?['):
            if fnmatch.fnmatch(f, s) or fnmatch.fnmatch(f, '*/' + s):
                return True
        elif f == s or f.endswith('/' + s) or f.startswith(s.rstrip('/') + '/') or ('/' + s.rstrip('/') + '/') in f:
            return True
    return False


def pct(c, t):
    return round(100 * c / t, 1) if t else None


def en_date(dt):
    return f'{dt:%B} {dt.day}, {dt.year}, {dt:%H:%M} UTC'


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--catalog', type=Path, required=True)
    p.add_argument('--results', type=Path, required=True)
    p.add_argument('--coverage', type=Path, default=None, help='Cobertura XML or lcov file.')
    p.add_argument('--coverage-target', type=float, default=None)
    p.add_argument('--project-name', default='')
    p.add_argument('--commit', default='')
    p.add_argument('--ref', default='')
    p.add_argument('--run-failed', action='store_true', help='The test command exited non-zero.')
    p.add_argument('--generated-at', default='')
    p.add_argument('--sample', action='store_true', help='Mark the report as sample data.')
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()

    cat = json.loads(a.catalog.read_text(encoding='utf-8'))
    res = json.loads(a.results.read_text(encoding='utf-8'))
    cases = res.get('cases', [])
    pairs, used = match(cat['tests'], cases)

    tests = []
    for ti, t in enumerate(cat['tests']):
        row = {k: t.get(k) for k in ('name', 'type', 'area', 'modules', 'file', 'line', 'covers', 'steps')}
        if ti in pairs:
            c = cases[pairs[ti]]
            row.update(status=c['status'], durationMs=c.get('durationMs'), message=c.get('message') or None)
            if c['status'] == 'skip' and not row['message']:
                row['message'] = 'Skipped by the runner.'
        else:
            row.update(status='notrun', durationMs=None,
                       message='Not found in the run results.' + (
                           ' The test command failed before running it.' if a.run_failed else ''))
        tests.append(row)
    extra = [c for i, c in enumerate(cases) if i not in used]
    for c in extra:
        tests.append({'name': c['name'], 'type': 'other', 'area': '', 'modules': [], 'file': '',
                      'line': None, 'covers': '', 'steps': [], 'status': c['status'],
                      'durationMs': c.get('durationMs'), 'message': c.get('message') or None})

    modules = [{'id': m['id'], 'description': m['description'], 'coverage': None} for m in cat['modules']]
    coverage = None
    if a.coverage and a.coverage.is_file():
        files = coverage_lines(a.coverage)
        tc = sum(c for c, _ in files.values())
        tt = sum(t for _, t in files.values())
        coverage = {'total': pct(tc, tt), 'target': a.coverage_target}
        for m, src in zip(modules, cat['modules']):
            hits = [v for f, v in files.items() if belongs(f, src['sources'])]
            m['coverage'] = pct(sum(c for c, _ in hits), sum(t for _, t in hits))
        if coverage['total'] is None:
            coverage = None

    # Gaps measured from the run come first, then the agent's.
    gaps = []
    fails = [t for t in tests if t['status'] == 'fail']
    if 0 < len(fails) <= 4:
        for t in fails:
            first = (t['message'] or 'No message from the runner.').splitlines()[0]
            gaps.append({'priority': 'high', 'title': f"Review the failure in {t['name']}", 'detail': first})
    elif fails:
        gaps.append({'priority': 'high', 'title': f'{len(fails)} tests failed',
                     'detail': 'Use the "Problems only" filter in the catalog to see each message.'})
    skipped = [t for t in tests if t['status'] == 'skip']
    if skipped:
        gaps.append({'priority': 'medium', 'title': f'{len(skipped)} test(s) skipped in the run',
                     'detail': ', '.join(t['name'] for t in skipped[:5]) + (' and others.' if len(skipped) > 5 else '.')})
    notrun = [t for t in tests if t['status'] == 'notrun']
    if notrun:
        gaps.append({'priority': 'high' if a.run_failed else 'medium',
                     'title': f'{len(notrun)} catalogued test(s) without a result',
                     'detail': 'The run failed before executing them.' if a.run_failed else
                     'The catalog name does not match the runner name, or the test is not registered in a suite.'})
    if extra:
        gaps.append({'priority': 'low', 'title': f'{len(extra)} test(s) from the run without a description',
                     'detail': 'They appear in the results but the agent did not catalogue them.'})
    gaps += cat['gaps']

    report = {
        'version': 1,
        'sample': a.sample,
        'project': {
            'name': a.project_name,
            'ref': a.ref,
            'commit': a.commit,
            'stack': ', '.join(x for x in (cat['language'], cat.get('buildTool'), cat['framework']) if x),
            'command': cat['testCommand'],
            'generatedAt': a.generated_at or en_date(datetime.now(timezone.utc)),
            'resultsSource': res.get('source', 'none'),
        },
        'coverage': coverage,
        'modules': modules,
        'tests': tests,
        'gaps': gaps[:20],
    }
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
    counts = {s: sum(1 for t in tests if t['status'] == s) for s in ('pass', 'fail', 'skip', 'notrun')}
    print(f'Report: {len(tests)} tests {counts}, coverage {coverage and coverage["total"]}.')


if __name__ == '__main__':
    main()
