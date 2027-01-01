import json
import os
import pathlib

import libjson.parser

from .client import call_github_api


def list_comments(
    repository: str, issue_number: int
) -> libjson.parser.JsonObject | None:
    return call_github_api(
        "GET", f"repos/{repository}/issues/{issue_number}/comments"
    )


def create_comment(
    repository: str, issue_number: int, body: str
) -> libjson.parser.JsonObject | None:
    return call_github_api(
        "POST",
        f"repos/{repository}/issues/{issue_number}/comments",
        {"body": body},
    )


def update_comment(
    repository: str, comment_id: int, body: str
) -> libjson.parser.JsonObject | None:
    return call_github_api(
        "PATCH",
        f"repos/{repository}/issues/comments/{comment_id}",
        {"body": body},
    )


def get_id() -> int:
    event_path = os.environ.get("GITHUB_EVENT_PATH")
    if event_path is None:
        raise RuntimeError(
            "Seems like GITHUB_EVENT_PATH is not set"
            ", are you outside a workflow context?"
        )

    with pathlib.Path(event_path).open() as event_file:
        event = json.load(event_file)

    return (event.get("issue") or event.get("pull_request") or event)["number"]
