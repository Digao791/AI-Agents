"""Summarize JUnit XML test cases without exposing failure logs."""
import argparse
import json
from pathlib import Path
import xml.etree.ElementTree as ET


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--reports', type=Path, action='append', required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    try:
        files = set()
        for path in a.reports:
            if not path.exists():
                raise ValueError(f'Report path missing: {path}')
            files.update(x.resolve() for x in (path.rglob('*.xml') if path.is_dir() else [path]))
        if not files:
            raise ValueError('No XML reports found')
        totals = dict(tests=0, passed=0, failures=0, errors=0, skipped=0)
        unsuccessful = []
        for path in sorted(files):
            if path.stat().st_size > 16*1024*1024:
                raise ValueError('XML report too large')
            data = path.read_bytes()
            if b'\x00' in data or b'<!DOCTYPE' in data.upper() or b'<!ENTITY' in data.upper():
                raise ValueError('Unsupported XML encoding or declaration')
            root = ET.fromstring(data)
            if root.tag not in {'testsuite','testsuites'}:
                raise ValueError(f'Not a JUnit report: {path.name}')
            for case in root.iter('testcase'):
                totals['tests'] += 1
                status = next((s for tag,s in [('error','errors'),('failure','failures'),('skipped','skipped')] if case.find(tag) is not None), 'passed')
                totals[status] += 1
                if status in {'errors','failures'}:
                    unsuccessful.append({'class': case.get('classname',''), 'name': case.get('name',''), 'status': status})
        status = 'failed' if totals['failures'] or totals['errors'] else 'passed' if totals['passed'] else 'not-executed'
        report = {'status': status, 'reportFiles': len(files), 'summary': totals, 'unsuccessfulTests': unsuccessful}
        a.output.parent.mkdir(parents=True, exist_ok=True)
        with a.output.open('x', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        print(f'Test report: {status}')
    except (OSError, ValueError, ET.ParseError) as e:
        p.exit(1, f'Report collection failed: {e}\n')

if __name__ == '__main__':
    main()
