import json
import os
import subprocess
from pathlib import Path

INITIAL_ACTIONS = {"opened", "reopened", "ready_for_review"}
TRUSTED_AUTHORS = {"OWNER", "MAINTAINER", "CONTRIBUTOR", "MEMBER"}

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

def main():
    event_name = os.environ["GITHUB_EVENT_NAME"]
    event_path = os.environ["GITHUB_EVENT_PATH"]
    event = json.loads(event_path.read_text(encoding="utf-8"))

    request = get_review_request(event_name, event)
    if request is None:
        return
    pr_number, trigger = request
    print(f"PR #{pr_number} review requested via {trigger} trigger.")

    repository = os.environ["GITHUB_REPOSITORY"]
    files = list_pr_files(repository, pr_number)

    for file in files:
        print(f"File: {file['filename']}, Status: {file['status']}, Changes: {file['changes']}")

if __name__ == "__main__":
    main()