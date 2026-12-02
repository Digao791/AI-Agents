import json
import os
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

def main():
    event_name = os.environ["GITHUB_EVENT_NAME"]
    event_path = os.environ["GITHUB_EVENT_PATH"]
    event = json.loads(event_path.read_text(encoding="utf-8"))

    request = get_review_request(event_name, event)
    if request is None:
        return
    pr_number, trigger = request

if __name__ == "__main__":
    main()