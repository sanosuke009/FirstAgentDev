from pathlib import Path

from schemas.repair_schema import RepairProposal
from utils.source_reader import read_source_files


PROJECT_ROOT = Path(__file__).resolve().parents[1]


class RepairAgent:

    def __init__(self, llm):
        self.llm = llm

    def propose(
        self,
        build_result: dict,
        build_analysis: dict,
        project_dir: str = "employee-app"
    ) -> RepairProposal:

        source_files = read_source_files([
            "pom.xml",
            "src/main/java/com/agentic/employee/Employee.java",
            "src/main/java/com/agentic/employee/EmployeeController.java"
        ],
        project_dir=project_dir
    )

        if build_result.get("status") == "SUCCESS":
            return RepairProposal(
                error_id="NONE",
                root_cause="Current Maven build succeeded. No repair required.",
                repairs=[],
                validation_command="mvn clean compile"
            )


        prompt = f"""
You are a Java Spring Boot Repair Agent.

Your responsibility is to propose minimal corrections
for compilation failures.

BUILD ERRORS:
{build_result.get("errors", [])}

FAILURE ANALYSIS:
{build_analysis.get("analysis", "")}

Rules:
1. Do not invent source code.
2. Do not change application architecture.
3. Prefer minimal corrections.
4. Preserve existing functionality.
5. Return only the affected files.
6. Do not execute commands.
7. Do not modify files.

ACTUAL SOURCE FILES:
{source_files}

Additional safety rules:

12. A historical error is not proof that the current
    source code is defective.

13. If the supplied source already contains the
    documented correction, return an empty repairs list.

14. Never downgrade dependency or plugin versions
    without evidence of incompatibility.

15. Do not propose changes merely to make a configuration
    more explicit or stylistically different.

16. Only propose corrections directly supported by
    the current source and build errors.

17. If the build error cannot be reproduced, explain
    the uncertainty instead of inventing a correction.

18. When no change is required, return:
    "repairs": []

Return a structured repair proposal.
"""

        return self.llm.generate_structured(
            prompt,
            RepairProposal
        )