"""Collect repository changes for documentation maintenance."""

import argparse
import json
import subprocess
from pathlib import Path


def git(project_dir, *args):
    result = subprocess.run(
        ["git", "-C", str(project_dir), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
        timeout=60,
    )

    return result.stdout.strip()


def is_valid_baseline(project_dir, baseline):
    if not baseline:
        return False

    result = subprocess.run(
        [
            "git",
            "-C",
            str(project_dir),
            "merge-base",
            "--is-ancestor",
            baseline,
            "HEAD",
        ],
        capture_output=True,
        timeout=60,
    )

    return result.returncode == 0


def get_changed_files(project_dir, baseline):
    output = git(
        project_dir,
        "diff",
        "--name-status",
        "--no-renames",
        "-z",
        baseline,
        "HEAD",
        "--",
    )

    fields = output.split("\0")
    changes = []

    for index in range(0, len(fields) - 1, 2):
        changes.append({
            "status": fields[index],
            "path": fields[index + 1],
        })

    return changes


def get_documentation_files(project_dir):
    files = []

    readme = project_dir / "README.md"

    if readme.is_file():
        files.append("README.md")

    docs_dir = project_dir / "docs"

    if docs_dir.is_dir():
        files.extend(
            path.relative_to(project_dir).as_posix()
            for path in docs_dir.rglob("*.md")
            if path.is_file() and not path.is_symlink()
        )

    return sorted(files)


def analyze(project_dir, baseline=None, mode="incremental"):
    head = git(project_dir, "rev-parse", "HEAD")

    valid_baseline = is_valid_baseline(
        project_dir,
        baseline,
    )

    effective_mode = mode
    fallback_reason = None

    if mode == "incremental" and not valid_baseline:
        effective_mode = "full"
        fallback_reason = (
            "No valid documentation baseline available."
        )

    changes = []

    if valid_baseline:
        changes = get_changed_files(
            project_dir,
            baseline,
        )

    return {
        "project": project_dir.name,
        "requestedMode": mode,
        "effectiveMode": effective_mode,
        "baseline": baseline if valid_baseline else None,
        "head": head,
        "fallbackReason": fallback_reason,
        "changedFiles": changes,
        "documentationFiles": get_documentation_files(
            project_dir
        ),
    }


def main():
    parser = argparse.ArgumentParser(
        description=__doc__
    )

    parser.add_argument(
        "--project-dir",
        type=Path,
        required=True,
    )

    parser.add_argument(
        "--baseline",
        default=None,
    )

    parser.add_argument(
        "--mode",
        choices=["incremental", "full", "audit"],
        default="incremental",
    )

    parser.add_argument(
        "--output",
        type=Path,
        required=True,
    )

    args = parser.parse_args()

    try:
        project_dir = args.project_dir.resolve()

        repository_root = Path(
            git(
                project_dir,
                "rev-parse",
                "--show-toplevel",
            )
        ).resolve()

        if repository_root != project_dir:
            raise ValueError(
                "Project directory must be the Git root."
            )

        report = analyze(
            project_dir,
            args.baseline,
            args.mode,
        )

        args.output.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        args.output.write_text(
            json.dumps(
                report,
                indent=2,
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )

        print(
            "Documentation analysis completed."
        )

        print(
            f"Mode: {report['effectiveMode']}"
        )

        print(
            f"Changed files: "
            f"{len(report['changedFiles'])}"
        )

        print(
            f"Existing documents: "
            f"{len(report['documentationFiles'])}"
        )

    except (
        OSError,
        ValueError,
        subprocess.SubprocessError,
    ) as error:
        parser.exit(
            1,
            f"Analysis failed: {error}\n",
        )


if __name__ == "__main__":
    main()
