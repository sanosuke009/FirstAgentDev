import subprocess
from pathlib import Path
from datetime import datetime, timezone
import os


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def run_maven(
    project_dir: str = "generated/employee-app",
    goals: tuple[str, ...] = ("clean", "compile"),
) -> dict:

    project_path = (PROJECT_ROOT / project_dir).resolve()

    if not project_path.is_relative_to(PROJECT_ROOT):
        raise ValueError("Project path must remain inside the repository")

    if not (project_path / "pom.xml").is_file():
        raise FileNotFoundError("pom.xml not found")

    allowed_goals = {"clean", "validate", "compile", "test", "package"}

    if not goals or any(goal not in allowed_goals for goal in goals):
        raise ValueError("Unsupported Maven goal")

    reports_dir = PROJECT_ROOT / "reports"
    reports_dir.mkdir(exist_ok=True)

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    log_file = reports_dir / f"maven_{timestamp}.log"

    maven_executable = "mvn.cmd" if os.name == "nt" else "mvn"

    command = [maven_executable, *goals]

    try:
        result = subprocess.run(
            command,
            cwd=project_path,
            capture_output=True,
            text=True,
            errors="replace",
            timeout=300,
            shell=False,
        )

        output = result.stdout + "\n" + result.stderr
        exit_code = result.returncode
        status = "SUCCESS" if exit_code == 0 else "FAILED"

    except subprocess.TimeoutExpired as exc:
        output = f"Maven execution timed out: {exc}"
        exit_code = -1
        status = "FAILED"

    except OSError as exc:
        output = f"Could not start Maven: {exc}"
        exit_code = -1
        status = "FAILED"

    log_file.write_text(output, encoding="utf-8")

    errors = [
        line.strip()
        for line in output.splitlines()
        if "[ERROR]" in line
    ]

    return {
        "status": status,
        "exit_code": exit_code,
        "command": command,
        "log_file": str(log_file),
        "errors": errors,
    }