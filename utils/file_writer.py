from pathlib import Path, PurePosixPath


ALLOWED_FILES = {
    "pom.xml",
    "src/main/java/com/agentic/employee/Application.java",
    "src/main/java/com/agentic/employee/Employee.java",
    "src/main/java/com/agentic/employee/EmployeeRepository.java",
    "src/main/java/com/agentic/employee/EmployeeService.java",
    "src/main/java/com/agentic/employee/EmployeeController.java",
    "src/main/resources/application.properties",
}


def save_generated_files(project, output_dir="generated/employee-app"):

    root = Path(output_dir).resolve()
    root.mkdir(parents=True, exist_ok=True)

    paths = [file.path.replace("\\", "/") for file in project.files]

    if len(paths) != len(set(paths)):
        raise ValueError("Duplicate generated file paths")

    if set(paths) != ALLOWED_FILES:
        raise ValueError(
            f"Unexpected file list. Expected: {sorted(ALLOWED_FILES)}"
        )

    # Validate every path before writing anything.
    for relative_path in paths:
        path = PurePosixPath(relative_path)

        if path.is_absolute() or ".." in path.parts:
            raise ValueError(f"Unsafe path: {relative_path}")

        destination = (root / relative_path).resolve()

        if not destination.is_relative_to(root):
            raise ValueError(f"Path escapes output directory: {relative_path}")

        if destination.exists():
            raise FileExistsError(
                f"Refusing to overwrite existing file: {destination}"
            )

    for file in project.files:
        relative_path = file.path.replace("\\", "/")
        destination = root / relative_path

        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(file.content, encoding="utf-8")

        print(f"Created: {destination}")