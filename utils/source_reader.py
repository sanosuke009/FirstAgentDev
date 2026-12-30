from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]

GENERATED_ROOT = (
    PROJECT_ROOT / "generated"
).resolve()

ALLOWED_EXTENSIONS = {".java", ".xml", ".properties"}


def read_source_file(
    relative_path: str,
    project_dir: str = "employee-app"
) -> str:

    project_path = (GENERATED_ROOT / project_dir).resolve()

    if not project_path.is_relative_to(GENERATED_ROOT):
        raise ValueError("Project directory is outside generated root")

    path = (project_path / relative_path).resolve()

    if not path.is_relative_to(project_path):
        raise ValueError("Access outside generated project is forbidden")

    if not path.is_file():
        raise FileNotFoundError(path)

    if path.suffix not in ALLOWED_EXTENSIONS:
        raise ValueError("Unsupported file type")

    return path.read_text(encoding="utf-8")


def read_source_files(
    paths: list[str],
    project_dir: str = "employee-app"
) -> dict[str, str]:

    return {
        path: read_source_file(path, project_dir)
        for path in paths
    }