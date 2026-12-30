from schemas.repair_schema import RepairProposal
from utils.source_reader import read_source_file


def validate_repair_proposal(
    proposal: RepairProposal,
    project_dir: str = "employee-app"
) -> dict:

    errors = []

    for repair in proposal.repairs:

        try:
            source = read_source_file(repair.file_path, project_dir=project_dir)

        except (ValueError, FileNotFoundError) as exc:
            errors.append(
                f"{repair.file_path}: {exc}"
            )
            continue

        if not repair.original_code:
            errors.append(
                f"{repair.file_path}: original_code is empty"
            )
            continue

        if not repair.corrected_code:
            errors.append(
                f"{repair.file_path}: corrected_code is empty"
            )
            continue

        occurrences = source.count(repair.original_code)

        if occurrences == 0:
            errors.append(
                f"{repair.file_path}: original_code does not match"
            )

        elif occurrences > 1:
            errors.append(
                f"{repair.file_path}: original_code is ambiguous"
            )

        elif repair.original_code == repair.corrected_code:
            errors.append(
                f"{repair.file_path}: no actual change proposed"
            )

    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "repair_count": len(proposal.repairs)
    }