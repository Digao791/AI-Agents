"""Collect per-test results from JUnit XML, AUnit XML or AUnit text output.

Writes {"source": ..., "cases": [{"name", "suite", "status", "durationMs", "message"}]}.
status is pass, fail or skip. Errors count as fail.
"""
import argparse
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

MAX_FILE = 20 * 1024 * 1024
ANSI = re.compile(r'\x1b\[[0-9;]*[A-Za-z]')
AUNIT_LINE = re.compile(r'^(OK|FAIL|ERROR)\s+(.+?)\s*$')


def clip(s, n=2000):
    s = (s or '').strip()
    return s if len(s) <= n else s[:n] + '…'


def seconds(v):
    try:
        return round(float(v) * 1000, 1)
    except (TypeError, ValueError):
        return None


def junit(root):
    cases = []
    for tc in root.iter('testcase'):
        status, message = 'pass', ''
        for tag in ('failure', 'error'):
            el = tc.find(tag)
            if el is not None:
                status = 'fail'
                message = '\n'.join(x for x in (el.get('message'), el.text) if x)
        sk = tc.find('skipped')
        if status == 'pass' and sk is not None:
            status = 'skip'
            message = sk.get('message') or sk.text or ''
        cases.append({'name': tc.get('name', ''), 'suite': tc.get('classname', ''),
                      'status': status, 'durationMs': seconds(tc.get('time')),
                      'message': clip(message)})
    return cases


def aunit_xml(root):
    cases = []
    for section in root:
        tag = section.tag.lower()
        if not tag.endswith('tests') and tag not in ('errors', 'failures'):
            continue
        status = 'pass' if 'success' in tag else 'fail'
        for t in section.iter('Test'):
            msg = ' '.join(filter(None, [
                t.findtext('FailureType'), t.findtext('Message'),
                t.findtext('Exception/Message'),
            ]))
            loc = t.find('Location')
            if loc is not None and loc.findtext('File'):
                msg += f"\nat {loc.findtext('File')}:{loc.findtext('Line') or '?'}"
            cases.append({'name': (t.findtext('Name') or '').strip(), 'suite': '',
                          'status': status, 'durationMs': None, 'message': clip(msg)})
    return cases


def aunit_text(path):
    cases, current = [], None
    for raw in path.read_text(encoding='utf-8', errors='replace').splitlines():
        line = ANSI.sub('', raw).rstrip()
        m = AUNIT_LINE.match(line)
        if m:
            current = {'name': m.group(2), 'suite': '',
                       'status': 'pass' if m.group(1) == 'OK' else 'fail',
                       'durationMs': None, 'message': ''}
            cases.append(current)
        elif current and current['status'] == 'fail' and line.startswith((' ', '\t')) and line.strip():
            current['message'] = clip((current['message'] + '\n' + line.strip()).strip())
        elif not line.strip() or not line.startswith((' ', '\t')):
            current = None
    return cases


def from_xml(path):
    if path.stat().st_size > MAX_FILE:
        raise ValueError(f'{path} is too large')
    root = ET.parse(path).getroot()
    if root.tag in ('testsuites', 'testsuite') or root.find('.//testcase') is not None:
        return 'junit', junit(root)
    return 'aunit-xml', aunit_xml(root)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--reports', type=Path, default=None, help='XML file or directory of XML files.')
    p.add_argument('--log', type=Path, default=None, help='Test output, parsed as AUnit text when no XML is found.')
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()

    source, cases = 'none', []
    files = []
    if a.reports and a.reports.is_dir():
        files = sorted(x for x in a.reports.rglob('*.xml') if x.is_file() and not x.is_symlink())
    elif a.reports and a.reports.is_file():
        files = [a.reports]
    for f in files:
        try:
            kind, found = from_xml(f)
        except (ET.ParseError, ValueError, OSError) as e:
            print(f'::warning::Skipping {f}: {e}')
            continue
        source = kind if source in ('none', kind) else 'mixed'
        cases += found
    if not cases and a.log and a.log.is_file():
        cases = aunit_text(a.log)
        if cases:
            source = 'aunit-text'

    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps({'source': source, 'cases': cases}, indent=2, ensure_ascii=False), encoding='utf-8')
    print(f'Collected {len(cases)} test results from {source}.')


if __name__ == '__main__':
    main()
