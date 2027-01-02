import argparse
import dataclasses
import json
import pathlib
import typing

import libgit.repository
import libgithub.workflow


@dataclasses.dataclass
class Job:
    action: typing.Literal["APPLY", "DESTROY"]
    plan: bool
    unit: str


def find_parent_unit(
    file: pathlib.Path,
) -> pathlib.Path | None:
    unit = next(
        (
            pathlib.Path(unit)
            for unit in file.parent.glob("*.tf")
            if file.name in unit.read_text()
        ),
        None,
    )

    reached_home = file == pathlib.Path().home().resolve()
    if unit is None and not reached_home:
        return find_parent_unit(file.parent)

    return unit


def build_job(file: libgit.repository.ChangedFile, plan: bool) -> Job:
    match file.status:
        case libgit.repository.Status.ADDED | libgit.repository.Status.MODIFIED:
            return Job(action="APPLY", plan=plan, unit=file.path.as_posix())
        case libgit.repository.Status.DELETED:
            return Job(action="DESTROY", plan=plan, unit=file.path.as_posix())

    raise RuntimeError("UNREACHABLE")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--plan", action="store_true")

    args = parser.parse_args()

    jobs: list[Job] = []
    for changed_file in libgit.repository.get_changed_files():
        extension = changed_file.path.suffix[1:]
        if extension not in ["tf", "yaml", "py"]:
            continue

        if extension in ["yaml", "py"]:
            unit = find_parent_unit(changed_file.path)
            if unit is None:
                continue
            changed_file.path = unit
            jobs.append(build_job(changed_file, args.plan))
        else:
            jobs.append(build_job(changed_file, args.plan))

    print(f"Found {len(jobs)} jobs to be done.")
    print(
        f"""::debug::{
            json.dumps([dataclasses.asdict(operation) for operation in jobs])
        }"""
    )

    try:
        libgithub.workflow.write_output(
            "job_list",
            json.dumps([dataclasses.asdict(operation) for operation in jobs]),
        )
    except Exception as e:
        print(f"Caught an exception: {e}")
