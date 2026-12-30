from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]

GENERATED_PROJECT = (
    PROJECT_ROOT / "generated" / "employee-app"
).resolve()

ALLOWED_EXTENSIONS = {".java", ".xml", ".properties"}


def read_source_file(relative_path: str) -> str:

    path = (GENERATED_PROJECT / relative_path).resolve()

    if not path.is_relative_to(GENERATED_PROJECT):
        raise ValueError("Access outside generated project is forbidden")

    if not path.is_file():
        raise FileNotFoundError(path)

    if path.suffix not in ALLOWED_EXTENSIONS:
        raise ValueError("Unsupported file type")

    return path.read_text(encoding="utf-8")


def read_source_files(paths: list[str]) -> dict[str, str]:

    return {
        path: read_source_file(path)
        for path in paths
    }