from pathlib import Path

def find_repo_root(start: Path | None = None) -> Path:
    start = start or Path(__file__).resolve()

    for path in (start, *start.parents):
        if (path / "pyproject.toml").is_file():
            return path

    raise RuntimeError("pyproject.toml not found – not inside a project?")