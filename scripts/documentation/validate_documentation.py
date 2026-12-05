"""Validate local references in modified Markdown files."""

import argparse
import re
import sys

from pathlib import Path
from urllib.parse import unquote, urlsplit


SCRIPTS_DIR = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(SCRIPTS_DIR))

from collect_changes import collect


LINK_PATTERN = re.compile(
    r"!?\[[^\]]*\]\(([^)\n]+)\)"
)


def is_documentation(path):
    return (
        path == "README.md"
        or (
            path.startswith("docs/")
            and path.lower().endswith(".md")
        )
    )


def remove_code_blocks(content):
    lines = []
    fence = None

    for line in content.splitlines():
        match = re.match(
            r"^\s*(`{3,}|~{3,})",
            line,
        )

        if match:
            marker = match.group(1)

            if fence is None:
                fence = marker

            elif (
                marker[0] == fence[0]
                and len(marker) >= len(fence)
            ):
                fence = None

            continue

        if fence is None:
            lines.append(line)

    return "\n".join(lines)


def extract_links(content):
    content = remove_code_blocks(content)

    content = re.sub(
        r"`[^`\n]*`",
        "",
        content,
    )

    return LINK_PATTERN.findall(content)


def validate_link(project_dir, document, link):
    link = link.strip()

    if link.startswith("<") and ">" in link:
        link = link[1:link.index(">")]
    else:
        link = re.split(
            r'\s+["\']',
            link,
            maxsplit=1,
        )[0]

    if not link or link.startswith("#"):
        return None

    parsed = urlsplit(link)

    if parsed.scheme or parsed.netloc:
        return None

    path = unquote(parsed.path)

    if not path:
        return None

    if path.startswith("/"):
        target = project_dir / path.lstrip("/")
    else:
        target = document.parent / path

    target = target.resolve()

    if not target.is_relative_to(project_dir):
        return (
            f"Reference outside repository: {link}"
        )

    if not target.exists():
        return f"Broken local reference: {link}"

    return None


def validate_document(project_dir, document):
    errors = []

    if not document.is_file():
        return ["Documentation file does not exist."]

    content = document.read_text(
        encoding="utf-8"
    )

    if not content.strip():
        errors.append(
            "Documentation file is empty."
        )

    for link in extract_links(content):
        error = validate_link(
            project_dir,
            document,
            link,
        )

        if error:
            errors.append(error)

    return errors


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
        default="HEAD",
    )

    args = parser.parse_args()

    project_dir = args.project_dir.resolve()

    try:
        report = collect(
            project_dir,
            args.baseline,
        )

        documents = [
            change["path"]
            for change in report["changes"]
            if change["status"] in {"A", "M"}
            and is_documentation(change["path"])
        ]

        if not documents:
            print(
                "No modified documentation files."
            )
            return

        total_errors = 0

        for name in documents:
            document = project_dir / name

            errors = validate_document(
                project_dir,
                document,
            )

            if errors:
                total_errors += len(errors)

                print(f"[FAIL] {name}")

                for error in errors:
                    print(f"  - {error}")

            else:
                print(f"[PASS] {name}")

        if total_errors:
            parser.exit(
                1,
                f"Validation failed: "
                f"{total_errors} error(s).\n",
            )

        print(
            f"Validated {len(documents)} document(s)."
        )

    except (OSError, ValueError) as error:
        parser.exit(
            1,
            f"Validation failed: {error}\n",
        )


if __name__ == "__main__":
    main()
