"""Render test-report.json into the fixed HTML template and a Markdown summary."""
import argparse
import html
import json
from pathlib import Path

TEMPLATE = Path(__file__).with_name('template.html')


def embed(data):
    # Safe inside <script type="application/json">: no closing tag, no HTML comments.
    s = json.dumps(data, ensure_ascii=False)
    return s.replace('<', '\\u003c').replace('>', '\\u003e').replace('&', '\\u0026') \
            .replace('\u2028', '\\u2028').replace('\u2029', '\\u2029')


def cell(v):
    return str(v).replace('|', '\\|').replace('\n', ' ') if v not in (None, '') else '-'


def summary(r):
    t = r['tests']
    n = {s: sum(1 for x in t if x['status'] == s) for s in ('pass', 'fail', 'skip', 'notrun')}
    cov = r.get('coverage')
    lines = [
        '## 📋 Test Report', '',
        '| Tests | Passed | Failed | Skipped | No result | Coverage |',
        '|---|---|---|---|---|---|',
        f"| {len(t)} | {n['pass']} | {n['fail']} | {n['skip']} | {n['notrun']} | "
        f"{str(round(cov['total'])) + '%' if cov else '-'} |", '',
    ]
    problems = [x for x in t if x['status'] != 'pass']
    if problems:
        lines += ['### Problems', '', '| Test | Status | File |', '|---|---|---|']
        lines += [f"| {cell(x['name'])} | {x['status']} | `{cell(x['file'])}` |" for x in problems[:30]]
        lines.append('')
    if r['gaps']:
        lines += ['### Recommendations', '']
        order = {'high': 0, 'medium': 1, 'low': 2}
        gaps = sorted(r['gaps'], key=lambda g: order.get(g['priority'], 3))
        lines += [f"- **{g['priority']}**: {cell(g['title'])}" for g in gaps]
        lines.append('')
    lines.append('The full report is in this run\'s `test-report` artifact.')
    return '\n'.join(lines) + '\n'


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--report', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--summary', type=Path, default=None)
    p.add_argument('--template', type=Path, default=TEMPLATE)
    a = p.parse_args()

    r = json.loads(a.report.read_text(encoding='utf-8'))
    name = r['project'].get('name')
    title = f'{name}: test report' if name else 'Test report'
    page = a.template.read_text(encoding='utf-8')
    for token in ('__TITLE__', '__REPORT_DATA__'):
        if page.count(token) != 1:
            raise SystemExit(f'Template must contain {token} exactly once')
    # Split first so text in the title or data can never be taken for a token.
    head, tail = page.split('__REPORT_DATA__')
    page = head.replace('__TITLE__', html.escape(title)) + embed(r) + tail
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(page, encoding='utf-8')
    if a.summary:
        a.summary.write_text(summary(r), encoding='utf-8')
    print(f'Rendered {a.output}')


if __name__ == '__main__':
    main()
