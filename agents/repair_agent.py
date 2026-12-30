from pathlib import Path

from schemas.repair_schema import RepairProposal


PROJECT_ROOT = Path(__file__).resolve().parents[1]


class RepairAgent:

    def __init__(self, llm):
        self.llm = llm

    def propose(
        self,
        build_result: dict,
        build_analysis: dict
    ) -> RepairProposal:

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

Return a structured repair proposal.
"""

        return self.llm.generate_structured(
            prompt,
            RepairProposal
        )