import os


def get_id() -> str:
    repository = os.environ.get("GITHUB_REPOSITORY")
    if repository is None:
        raise RuntimeError(
            "Seems like GITHUB_REPOSITORY is not set"
            ", are you outside a workflow context?"
        )
    return repository
