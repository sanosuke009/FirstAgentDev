from agents.repair_agent import RepairAgent
from agents.build_failure_analyzer import BuildFailureAnalyzer
from llm.gemini_client import GeminiClient
from utils.maven_runner import run_maven
from utils.repair_validator import validate_repair_proposal


def main():

    project_dir = "employee-app-repair-test"

    llm = GeminiClient()

    analyzer = BuildFailureAnalyzer(llm)
    repair_agent = RepairAgent(llm)

    build_result = run_maven(
        project_dir=f"generated/{project_dir}",
        goals=("clean", "compile")
    )

    print("\nBuild Status:", build_result["status"])

    if build_result["status"] == "SUCCESS":
        print("No repair required.")
        return

    analysis = analyzer.analyze(build_result)

    proposal = repair_agent.propose(
        build_result,
        analysis,
        project_dir=project_dir
    )

    validation = validate_repair_proposal(
        proposal,
        project_dir=project_dir
    )

    print("\nRepair Proposal:")
    print(proposal.model_dump_json(indent=2))

    print("\nValidation:")
    print(validation)


if __name__ == "__main__":
    main()