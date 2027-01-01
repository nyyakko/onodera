import dataclasses
import enum
import os
import pathlib
import subprocess
import typing


class Status(enum.StrEnum):
    ADDED = "A"
    DELETED = "D"
    MODIFIED = "M"
    UNTRACKED = "??"


@dataclasses.dataclass
class ChangedFile:
    path: pathlib.Path
    status: typing.Literal[
        Status.ADDED, Status.DELETED, Status.MODIFIED, Status.UNTRACKED
    ]


def _command(arguments: list[str]) -> subprocess.CompletedProcess[str]:
    try:
        result = subprocess.run(
            ["git", *arguments], capture_output=True, text=True, check=True
        )
    except FileNotFoundError as e:
        raise RuntimeError(f"Executable not found: {e.filename}") from e
    except subprocess.CalledProcessError as e:
        raise RuntimeError(
            f"Command failed (exit {e.returncode}): {e.stderr}"
        ) from e
    return result


def get_root_directory() -> pathlib.Path:
    return pathlib.Path(
        _command(["rev-parse", "--show-toplevel"]).stdout.strip()
    )


def get_changed_files() -> list[ChangedFile]:
    base = os.environ.get("GITHUB_BASE_REF")
    if base is None:
        raise RuntimeError(
            "Seems like GITHUB_BASE_REF is not set"
            ", are you outside a workflow context?"
        )

    files = (
        _command(
            [
                "-c",
                "core.quotePath=false",
                "diff",
                "--name-status",
                f"origin/{base}...HEAD",
            ]
        )
        .stdout.strip()
        .splitlines()
    )
    root = get_root_directory()

    changed_files: list[ChangedFile] = []
    for file in files:
        [status, path] = file.strip().split("\t")
        changed_files.append(
            ChangedFile(path=root / pathlib.Path(path), status=Status(status))
        )

    return changed_files
