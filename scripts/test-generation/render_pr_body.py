"""Render the Test Generator pull request description."""
import argparse
import json
from pathlib import Path

REPORT_LIMIT = 20000


def load(path):
    if path and path.is_file():
        return json.loads(path.read_text(encoding='utf-8'))
    return None


def cell(value):
    return str(value).replace('|', '\\|').replace('\n', ' ') if value not in (None, '') else '-'


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--declaration', type=Path, required=True)
    p.add_argument('--changes', type=Path, required=True)
    p.add_argument('--results', type=Path, default=None)
    p.add_argument('--agent-report', type=Path, default=None)
    p.add_argument('--repair-attempts', type=int, default=0)
    p.add_argument('--commit', required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()

    config = load(a.declaration)
    changes = load(a.changes)['changes']
    results = load(a.results)
    created = [c['path'] for c in changes if c['status'] == 'A']
    updated = [c['path'] for c in changes if c['status'] == 'M']

    lines = [
        '## 🧪 Test Generation',
        '',
        'Automated test generation',
        'performed by AI-Agents.',
        '',
        '| Property | Value |',
        '|---|---|',
        f'| Commit | {a.commit} |',
        f'| Language | {cell(config["language"])} |',
        f'| Build tool | {cell(config["buildTool"])} |',
        f'| Framework | {cell(config["framework"])} |',
        f'| Test command | `{cell(config["testCommand"])}` |',
        f'| Test setup created | {"Yes" if config["bootstrapped"] else "No"} |',
        f'| Repair attempts | {a.repair_attempts} |',
        '',
        '## 📂 Changes',
        '',
        '| File | Action |',
        '|---|---|',
        *[f'| `{cell(x)}` | ✨ Created |' for x in created],
        *[f'| `{cell(x)}` | ➕ Tests added |' for x in updated],
        '',
        '## ✅ Validation',
        '',
        '- Test scope validated: only new test files and additions to existing tests.',
        '- Production code, build files and CI configuration unchanged.',
        f'- Full test suite executed with `{cell(config["testCommand"])}` and passed.',
    ]
    if a.repair_attempts:
        lines.append(f'- Generated tests were fixed by the agent after {a.repair_attempts} failed run(s); '
                     'the scope was validated again after each fix.')

    if results:
        s = results['summary']
        lines += [
            '',
            '## 📊 Test Results',
            '',
            '| Tests | Passed | Failures | Errors | Skipped |',
            '|---|---|---|---|---|',
            f'| {s["tests"]} | {s["passed"]} | {s["failures"]} | {s["errors"]} | {s["skipped"]} |',
        ]

    if a.agent_report and a.agent_report.is_file():
        report = a.agent_report.read_text(encoding='utf-8', errors='replace').strip()
        if len(report) > REPORT_LIMIT:
            report = report[:REPORT_LIMIT] + '\n\n[Report truncated]'
        lines += [
            '',
            '## 🤖 Agent Report',
            '',
            '<details>',
            '<summary>Analysis, covered scenarios and deferred items</summary>',
            '',
            report,
            '',
            '</details>',
        ]

    lines += [
        '',
        '## Review',
        '',
        'Review test scenarios, assertions',
        'and coverage relevance',
        'before merging.',
        '',
    ]
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text('\n'.join(lines), encoding='utf-8')


if __name__ == '__main__':
    main()
