import json
from pathlib import Path

from orchestrator.graph import build_graph


def main():

    graph = build_graph()

    initial_state = {
        "requirement": """
        Build an Employee Management web application.

        Requirements:
        - Create employees
        - View employees
        - Update employees
        - Delete employees
        - PostgreSQL database
        - REST API
        """,
        "architecture": {},
        "status": "PENDING",
        "build_result": {},
        "build_analysis": {},
        "repair_proposal": None,
        "repair_validation": {},
        "repair_result": {},
        "repair_attempts": 0
    }

    result = graph.invoke(initial_state)

    print("\nPipeline Status:", result["status"])
    print("Repair Attempts:", result["repair_attempts"])
    print("Build Result:", result["build_result"])

    if result.get("repair_proposal"):
        print(
            result["repair_proposal"].model_dump_json(indent=2)
        )

    print("\nPipeline Status:")
    print(result["status"])

    print("\nBuild Result:")
    print(result["build_result"])

    if result.get("build_analysis"):
        print("\nBuild Failure Analysis:")
        print(result["build_analysis"])

    print("\n=== ARCHITECTURE JSON ===\n")

    print(
        json.dumps(
            result["architecture"],
            indent=2
        )
    )

    print("\nStatus:", result["status"])
    print("\nBuild Result:")
    print(result["build_result"])

    output_dir = Path("generated")
    output_dir.mkdir(exist_ok=True)

    output_file = output_dir / "architecture.json"

    output_file.write_text(
        json.dumps(result["architecture"], indent=2),
        encoding="utf-8"
    )

    print(f"\nArchitecture saved to: {output_file}")


if __name__ == "__main__":
    main()