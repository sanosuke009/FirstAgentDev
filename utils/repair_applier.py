from pathlib import Path

from schemas.repair_schema import RepairProposal
from utils.source_reader import read_source_file
from utils.repair_validator import validate_repair_proposal


PROJECT_ROOT = Path(__file__).resolve().parents[1]
GENERATED_ROOT = (PROJECT_ROOT / "generated").resolve()


def apply_repair(
    proposal: RepairProposal,
    project_dir: str = "employee-app-repair-test"
) -> dict:

    # Restrict automatic changes to the isolated test project.
    if project_dir != "employee-app-repair-test":
        raise ValueError("Only the isolated test project can be modified")

    validation = validate_repair_proposal(
        proposal,
        project_dir=project_dir
    )

    if not validation["valid"]:
        return {
            "status": "REJECTED",
            "errors": validation["errors"]
        }

    if not proposal.repairs:
        return {
            "status": "NO_CHANGES",
            "files": []
        }

    project_path = (GENERATED_ROOT / project_dir).resolve()

    # Collect all changes before writing any file.
    updates = {}
    originals = {}

    for repair in proposal.repairs:

        path = (project_path / repair.file_path).resolve()

        if not path.is_relative_to(project_path):
            raise ValueError("Invalid repair path")

        original = read_source_file(
            repair.file_path,
            project_dir=project_dir
        )

        # Support multiple repairs to the same file.
        current = updates.get(path, original)

        if current.count(repair.original_code) != 1:
            raise ValueError(
                f"Replacement is not unique: {repair.file_path}"
            )

        updates[path] = current.replace(
            repair.original_code,
            repair.corrected_code,
            1
        )

        originals[path] = original

    # Human approval
    print("\nFiles proposed for modification:")

    for path in updates:
        print(f"- {path.relative_to(project_path)}")

    approval = input(
        "\nType APPROVE to apply these changes: "
    )

    if approval != "APPROVE":
        return {
            "status": "CANCELLED",
            "files": []
        }

    try:
        for path, content in updates.items():
            path.write_text(content, encoding="utf-8")

    except Exception:
        for path, content in originals.items():
            path.write_text(content, encoding="utf-8")
        raise

    return {
        "status": "APPLIED",
        "files": [
            str(path.relative_to(project_path))
            for path in updates
        ],
        "originals": originals
    }


def rollback_repair(originals: dict):

    for path, content in originals.items():
        Path(path).write_text(content, encoding="utf-8")