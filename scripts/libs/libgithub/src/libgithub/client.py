import json
import subprocess
import typing

import libjson.parser


def _command(
    arguments: list[str], request_body: str | None
) -> subprocess.CompletedProcess[str]:
    try:
        result = subprocess.run(
            ["gh", "api", *arguments],
            input=request_body,
            capture_output=True,
            text=True,
            check=True,
        )
    except FileNotFoundError as e:
        raise RuntimeError(f"Executable not found: {e.filename}") from e
    except subprocess.CalledProcessError as e:
        raise RuntimeError(
            f"Command failed (exit {e.returncode}): {e.stderr}"
        ) from e
    return result


def call_github_api(
    method: str, path: str, payload: dict[str, typing.Any] | None = None
) -> libjson.parser.JsonObject | None:
    arguments = ["--method", method, path]
    request_body = None
    if payload is not None:
        arguments += ["--input", "-"]
        request_body = json.dumps(payload)

    response = _command(arguments, request_body)
    if not response.stdout.strip():
        return None

    return libjson.parser.parse_json_from_text(response.stdout)
