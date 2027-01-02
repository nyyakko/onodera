import argparse
import dataclasses
import pathlib
import os

import libgit.repository
import libgithub.issues
import libgithub.repository
import libjson.parser
import libmarkdown.document
import libmarkdown.inline

from .comment import find_comment_from_bot_containing_text


@dataclasses.dataclass
class Change:
    action: str
    resource: str


def get_changes(plan: libjson.parser.JsonObject) -> list[Change]:
    changes: list[Change] = []

    for resource_change in (
        libjson.parser.get(plan, list, "resource_changes") or []
    ):
        actions = (
            libjson.parser.get(resource_change, list, "change", "actions") or []
        )
        if actions not in (["no-op"], ["read"]):
            action = "+".join(list([str(action) for action in actions]))
            changes.append(
                Change(
                    action=action,
                    resource=str(
                        libjson.parser.get(resource_change, str, "address")
                        or ""
                    ),
                )
            )

    return changes


def action_suffix(action: str) -> str:
    match action:
        case "create":
            return "${{\\color{Green}\\small{\\texttt{creating}}}}$"
        case "delete":
            return "${{\\color{Red}\\small{\\texttt{deleting}}}}$"
        case "update":
            return "${{\\color{Goldenrod}\\small{\\texttt{updating}}}}$"
    raise RuntimeError("UNREACHABLE")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--unit", type=pathlib.Path, required=True)
    parser.add_argument("--plan-file", type=pathlib.Path, required=True)

    args = parser.parse_args()

    plan_file = pathlib.Path(args.plan_file)
    plan = libjson.parser.parse_json_from_file(plan_file)
    changes = get_changes(plan)

    creations_count = sum(1 for change in changes if change.action == "create")
    deletions_count = sum(1 for change in changes if change.action == "delete")
    updates_count = sum(1 for change in changes if change.action == "update")
    replacements_count = sum(
        1 for change in changes if change.action == "delete+create"
    )

    workspace = (
        os.environ.get("GITHUB_WORKSPACE")
        or libgit.repository.get_root_directory()
    )

    message_builder = (
        libmarkdown.document.MarkdownBuilder()
        .paragraph(f"<!-- {args.unit} -->")
        .heading(3, "Detected Changes")
    )

    if not libjson.parser.get(plan, bool, "errored"):
        (
            message_builder.heading(
                4, f"Unit: {args.unit.relative_to(workspace)} ✅"
            )
            .paragraph(
                f"Creations: {creations_count} | Deletions: {deletions_count} | "
                f"Updates: {updates_count} | Replacements: {replacements_count}"
            )
            .collapsed(
                "Details",
                "\n".join(
                    [
                        f"{action_suffix(change.action)} {change.resource}"
                        for change in changes
                    ]
                ),
            )
        )
    else:
        error_file = os.environ.get("TERRAFORM_STDERR_LOG_FILE")
        if error_file is None:
            raise RuntimeError(
                "Seems like TERRAFORM_STDERR_LOG_FILE is not set."
            )
        error = pathlib.Path(error_file).read_text()[1:-1]
        (
            message_builder.heading(
                4, f"Unit: {args.unit.relative_to(workspace)} ❌"
            )
            .paragraph("Errors occurred when running plan.")
            .collapsed("Details", libmarkdown.inline.code(error))
        )

    message = message_builder.build()

    try:
        repository_id = libgithub.repository.get_id()
        issue_id = libgithub.issues.get_id()
        comments = libgithub.issues.list_comments(repository_id, issue_id) or {}
        bot_comment = find_comment_from_bot_containing_text(comments, args.unit.as_posix()) or {}
        if bot_comment:
            libgithub.issues.update_comment(
                repository_id, libjson.parser.get(bot_comment, int, "id") or -1, message
            )
        else:
            libgithub.issues.create_comment(repository_id, issue_id, message)
    except Exception as e:
        print(f"Caught an exception: {e}")
        return 1

    return 0
