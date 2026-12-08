"""Read and validate the execution declaration written by the Test Generator."""
import argparse
import json
from pathlib import Path
import shutil

DECLARATION = Path('.ai-agents/test-generation.json')


def text(data, key, required=True):
    value = data.get(key)
    if value is None and not required:
        return ''
    if not isinstance(value, str) or not value.strip() or '\n' in value or '\r' in value or len(value) > 500:
        raise ValueError(f'Invalid "{key}"')
    return value.strip()


def relative(root, value, key):
    if not value:
        return ''
    path = (root / value).resolve()
    if not path.is_relative_to(root):
        raise ValueError(f'"{key}" must stay inside the repository')
    return str(path.relative_to(root)) or '.'


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--project-dir', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--github-output', type=Path, default=None)
    a = p.parse_args()
    root = a.project_dir.resolve()
    source = root / DECLARATION
    try:
        if not source.is_file() or source.is_symlink():
            raise ValueError(f'{DECLARATION} was not created by the agent')
        if source.stat().st_size > 64 * 1024:
            raise ValueError('Declaration too large')
        data = json.loads(source.read_text(encoding='utf-8'))
        if not isinstance(data, dict):
            raise ValueError('Declaration must be a JSON object')
        config = {
            'language': text(data, 'language'),
            'buildTool': text(data, 'buildTool', required=False),
            'framework': text(data, 'framework'),
            'testCommand': text(data, 'testCommand'),
            'workingDirectory': relative(root, text(data, 'workingDirectory', required=False) or '.', 'workingDirectory'),
            'reports': relative(root, text(data, 'reports', required=False), 'reports'),
            'bootstrapped': data.get('bootstrapped') is True,
        }
        a.output.parent.mkdir(parents=True, exist_ok=True)
        a.output.write_text(json.dumps(config, indent=2, ensure_ascii=False), encoding='utf-8')
        if a.github_output:
            with a.github_output.open('a', encoding='utf-8') as f:
                for key in ('testCommand', 'workingDirectory', 'reports'):
                    f.write(f'{key}={config[key]}\n')
        print(json.dumps(config, indent=2, ensure_ascii=False))
    except (OSError, ValueError) as e:
        p.exit(1, f'Declaration rejected: {e}\n')
    finally:
        # The declaration is workflow metadata, never part of the pull request.
        shutil.rmtree(root / DECLARATION.parent, ignore_errors=True)


if __name__ == '__main__':
    main()
