import json
import os
import subprocess
import sys
import html
import re
from tempfile import TemporaryDirectory
from pathlib import Path

INITIAL_ACTIONS = {"opened", "reopened", "ready_for_review"}
TRUSTED_AUTHORS = {"OWNER", "MEMBER", "COLLABORATOR"}
PATCH_BUDGET_BYTES = 42_000  # 42 KB
REVIEW_MARKER = "<!-- ai-agents-pr-review -->"
REVIEW_BOT_LOGIN = "github-actions[bot]"

def get_review_request(event_name, event):
    if event_name == "pull_request_target":
        pr = event["pull_request"]
        if event["action"] in INITIAL_ACTIONS and not pr["draft"]:
            return pr["number"], "automatic"
    
    if event_name == "issue_comment" and event["action"] == "created":
        issue = event["issue"]
        comment = event["comment"]
        if(
            "pull_request" in issue and
            comment["user"]["type"] == "User" and
            comment["author_association"] in TRUSTED_AUTHORS and
            comment["body"].strip().lower() == "/pr-agent review"
        ):
            return issue["number"], "manual"
    return None


def list_pr_files(repository, pr_number):
    endpoint = f"repos/{repository}/pulls/{pr_number}/files?per_page=100"
    result = subprocess.run(
        ["gh", "api", endpoint, "--paginate", "--slurp"],
        capture_output=True,
        text=True,
        check=True,
        encoding="utf-8",
        timeout=60,
    )
    pages = json.loads(result.stdout)
    return [file for page in pages for file in page]

def collect_patches(files):
    patches = []
    remaining = PATCH_BUDGET_BYTES

    for file in files:
        patch = file.get("patch")
        if not patch:
            continue
        entry = {
            "filename": file["filename"],
            "status": file["status"],
            "patch": patch,
        }
        size = len(json.dumps(entry, ensure_ascii=False).encode("utf-8"))

        if size <= remaining:
            patches.append(entry)
            remaining -= size
    return patches

def build_review_prompt(patches):
    scripts_dir = Path(__file__).resolve().parent
    repo_root = scripts_dir.parent.parent
    task_path = repo_root / "prompts" / "pr-review.md"
    task = task_path.read_text(encoding="utf-8").strip()
    prepare_script = scripts_dir.parent / "prepare_prompt.py"

    with TemporaryDirectory() as temp_dir:
        context_path = Path(temp_dir) / "pr-diff.json"
        prompt_path = Path(temp_dir) / "prompt.txt"

        context_path.write_text(
            json.dumps({"files": patches}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

        subprocess.run(
            [
                sys.executable,
                str(prepare_script),
                "--agent", "code-reviewer",
                "--skill", "code-review",
                "--task", task,
                "--context", str(context_path), 
                "--output", str(prompt_path),
            ],
            check = True,
            timeout = 30,
        )

        return prompt_path.read_text(encoding="utf-8")

def validate_review(review, patches):
    if not isinstance(review, dict):
        raise ValueError("Review must be a JSON object.")

    summary = review.get("summary")
    changes = review.get("changes")
    findings = review.get("findings")

    if not isinstance(summary, str) or not summary.strip():
        raise ValueError("Review must have a summary.")

    if not isinstance(changes, list) or not all(
        isinstance(change, str) and change.strip() for change in changes
    ):
        raise ValueError("Review must have a list of changes.")

    if not isinstance(findings, list):
        raise ValueError("Review must have a list of findings.")

    patches_by_file = {item["filename"]: item["patch"] for item in patches}
    severities = {"critical", "high", "medium", "low"}
    required_fields = ("severity", "filename", "title", "impact", "suggestion")

    for finding in findings:
        if not isinstance(finding, dict) or not all(
            isinstance(finding.get(field), str) and finding[field].strip()
            for field in required_fields
        ):
            raise ValueError("Review must have valid findings.")

        if finding["severity"] not in severities:
            raise ValueError("Review must have valid findings.")

        patch = patches_by_file.get(finding["filename"])
        if patch is None:
            raise ValueError("Review must have valid findings.")

        snippet = finding.get("snippet")
        if not isinstance(snippet, str) or not snippet.strip() or snippet not in patch:
            finding["snippet"] = ""

    return review

def run_review(prompt, patches):
    args = [
        "copilot",
        "--silent",
        "--no-ask-user",
        "--disable-builtin-mcps",
        "--available-tools=pr_review_no_tools",
    ]

    env = os.environ.copy()
    env.pop("GH_TOKEN", None)
    env.pop("GITHUB_TOKEN", None)

    with TemporaryDirectory() as work_dir:
        try:
            result = subprocess.run(
                args,
                input=prompt,
                cwd=work_dir,
                env=env,
                capture_output=True,
                encoding="utf-8",
                check=True,
                timeout=240,
            )
        except FileNotFoundError:
            raise RuntimeError("Copilot CLI was not found in PATH") from None
        except subprocess.CalledProcessError as e:
            raise RuntimeError(f"Copilot CLI failed with code {e.returncode}") from None
        except subprocess.TimeoutExpired:
            raise RuntimeError("Copilot CLI timed out after 240 seconds") from None
    
    try:
        review = json.loads(result.stdout)
    except json.JSONDecodeError as e:
        raise RuntimeError(f"Failed to parse Copilot CLI output as JSON: {e.msg}") from None

    return validate_review(review, patches)

def find_review_comment(repository, pr_number):
    endpoint = f"repos/{repository}/issues/{pr_number}/comments?per_page=100"
    result = subprocess.run(
        ["gh", "api", endpoint, "--paginate", "--slurp"],
        capture_output=True,
        check=True,
        encoding="utf-8",
        timeout=60,
    )

    pages = json.loads(result.stdout)
    for page in reversed(pages):
        for comment in reversed(page):
            author = comment.get("user") or {}
            body = comment.get("body") or ""

            if author.get("login") == REVIEW_BOT_LOGIN and body.startswith(REVIEW_MARKER):
                return comment

    return None

def markdown_text(value):
    text = html.escape(" ".join(value.split()))
    return re.sub(r"([\\`*_{}\[\]()#+.!|~@:-])", r"\\\1", text)


def render_review(review, patch_count, file_count):
    severity_labels = {
        "critical": "Critical",
        "high": "High",
        "medium": "Medium",
        "low": "Low",
    }

    lines = [
        REVIEW_MARKER,
        "",
        "## 🧭 Pull Request Review",
        "",
        markdown_text(review["summary"]),
    ]

    if review["changes"]:
        lines.extend(["", "### Changes", ""])
        lines.extend(f"- {markdown_text(change)}" for change in review["changes"])

    if review["findings"]:
        lines.extend(["", "<details>", "<summary>Points of Attention and Improvements</summary>", ""])

        for finding in review["findings"]:
            severity = severity_labels[finding["severity"]]
            title = markdown_text(finding["title"])
            filename = markdown_text(finding["filename"])
            impact = markdown_text(finding["impact"])
            suggestion = markdown_text(finding["suggestion"])

            lines.extend([
                f"**{severity} · {title}**",
                "",
                f"File: {filename}",
                "",
                impact,
                "",
                f"**Suggestion:** {suggestion}",
                "",
            ])

            snippet = finding["snippet"]
            if snippet:
                longest = max((len(run) for run in re.findall(r"~+", snippet)), default=0)
                fence = "~" * max(3, longest + 1)
                lines.extend([f"{fence}diff", snippet, fence, ""])

        lines.append("</details>")

    if patch_count < file_count:
        lines.extend(["", f"_Patches analyzed: {patch_count}/{file_count} files returned._"])

    lines.extend(["", "---", "To update the review, use `/pr-agent review`."])
    return "\n".join(lines)

def publish_review(repository, pr_number, existing_comment, body):
    if existing_comment is None:
        method = "POST"
        endpoint = f"repos/{repository}/issues/{pr_number}/comments"
    else:
        if existing_comment["body"] == body:
            return existing_comment

        method = "PATCH"
        endpoint = f"repos/{repository}/issues/comments/{existing_comment['id']}"

    result = subprocess.run(
        ["gh", "api", "--method", method, endpoint, "--input", "-"],
        input=json.dumps({"body": body}),
        capture_output=True,
        encoding="utf-8",
        check=True,
        timeout=60,
    )

    return json.loads(result.stdout)

def main():
    event_name = os.environ["GITHUB_EVENT_NAME"]
    event_path = Path(os.environ["GITHUB_EVENT_PATH"])
    event = json.loads(event_path.read_text(encoding="utf-8"))

    request = get_review_request(event_name, event)
    if request is None:
        return
    pr_number, trigger = request
    print(f"PR #{pr_number} review requested via {trigger} trigger.")

    repository = os.environ["GITHUB_REPOSITORY"]
    existing_comment = find_review_comment(repository, pr_number)

    if trigger == "automatic" and existing_comment is not None:
        print("A review already exists. Skipping automatic review.")
        return

    files = list_pr_files(repository, pr_number)
    patches = collect_patches(files)

    if not patches:
        print("No text patches are available for review.")
        return

    try:
        prompt = build_review_prompt(patches)
        review = run_review(prompt, patches)
    except (RuntimeError, ValueError, OSError, subprocess.SubprocessError) as e:
        raise SystemExit(f"Error generating review: {e}") from None

    body = render_review(review, len(patches), len(files))
    action = "create" if existing_comment is None else "update"

    if os.environ.get("GITHUB_ACTIONS") != "true":
        print(f"Preview: would {action} a review comment.")
        print(body)
        return

    try:
        comment = publish_review(repository, pr_number, existing_comment, body)
    except subprocess.CalledProcessError as exc:
        raise SystemExit(
            f"Failed to {action} the review comment (gh exit code {exc.returncode})."
        ) from None

    print(f"Review comment: {comment['html_url']}")
    

if __name__ == "__main__":
    main()