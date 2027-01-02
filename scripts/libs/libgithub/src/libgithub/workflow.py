import os
import pathlib


def write_output(name: str, value: str) -> None:
    target = os.environ.get("GITHUB_OUTPUT")
    if target is None:
        raise RuntimeError(
            "Seems like GITHUB_OUTPUT is not set"
            ", are you outside a workflow context?"
        )

    with pathlib.Path(target).open("a") as output:
        output.write(f"{name}={value}\n")
