from agents.repair_agent import RepairAgent
from agents.build_failure_analyzer import BuildFailureAnalyzer
from llm.gemini_client import GeminiClient

from utils.maven_runner import run_maven
from utils.repair_applier import apply_repair, rollback_repair


def main():

    project_dir = "employee-app-repair-test"

    llm = GeminiClient()

    analyzer = BuildFailureAnalyzer(llm)
    repair_agent = RepairAgent(llm)

    # First, verify that the test project really fails.
    build_result = run_maven(
        project_dir=f"generated/{project_dir}",
        goals=("clean", "compile")
    )

    if build_result["status"] == "SUCCESS":
        print("Build already successful. No repair needed.")
        return

    analysis = analyzer.analyze(build_result)

    proposal = repair_agent.propose(
        build_result,
        analysis,
        project_dir=project_dir
    )

    print("\nRepair Proposal:")
    print(proposal.model_dump_json(indent=2))

    result = apply_repair(
        proposal,
        project_dir=project_dir
    )

    if result["status"] != "APPLIED":
        print("\nRepair not applied:", result["status"])
        return

    # Recompile after applying the repair.
    validation = run_maven(
        project_dir=f"generated/{project_dir}",
        goals=("clean", "compile")
    )

    if validation["status"] == "SUCCESS":
        print("\nREPAIR SUCCESSFUL")
        print("Maven compilation passed.")
    else:
        print("\nREPAIR FAILED")
        print("Restoring original files.")

        rollback_repair(result["originals"])

        print("Original files restored.")


if __name__ == "__main__":
    main()