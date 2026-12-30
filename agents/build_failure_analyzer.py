from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]


class BuildFailureAnalyzer:

    def __init__(self, llm):
        self.llm = llm

    def load_known_errors(self):
        errors_dir = PROJECT_ROOT / "knowledge_base" / "errors"

        if not errors_dir.exists():
            return ""

        records = []

        for file in sorted(errors_dir.glob("JAVA-*.md")):
            records.append(file.read_text(encoding="utf-8"))

        return "\n\n".join(records)

    def analyze(self, build_result: dict):

        if build_result["status"] == "SUCCESS":
            return {
                "status": "NO_ERROR",
                "analysis": "Maven build completed successfully."
            }

        known_errors = self.load_known_errors()

        error_messages = "\n".join(
            build_result.get("errors", [])
        )

        prompt = f"""
You are a Java Maven Build Failure Analysis Agent.

Analyze the compilation failure below.

MAVEN ERRORS:
{error_messages}

KNOWN ERROR KNOWLEDGE BASE:
{known_errors}

Your responsibilities:

1. Identify the most likely root cause.
2. Check whether the error matches a known issue.
3. Recommend the smallest possible correction.
4. Identify the files requiring modification.
5. Explain how to validate the correction.

Rules:
- Do not modify source files.
- Do not execute commands.
- Do not invent missing source code.
- Distinguish confirmed facts from hypotheses.
- Only recommend knowledge-base fixes when applicable.

Return a concise technical analysis.
"""

        analysis = self.llm.generate(prompt)

        return {
            "status": "ANALYZED",
            "analysis": analysis,
            "errors": build_result.get("errors", [])
        }