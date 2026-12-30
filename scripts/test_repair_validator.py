from agents.repair_agent import RepairAgent
from llm.gemini_client import GeminiClient
from utils.repair_validator import validate_repair_proposal


def main():

    llm = GeminiClient()
    agent = RepairAgent(llm)

    build_result = {
        "status": "FAILED",
        "errors": [
            "[ERROR] EmployeeController.java:[32,10] cannot find symbol",
            "[ERROR] symbol: method setId(java.lang.Long)"
        ]
    }

    build_analysis = {
        "analysis": """
Historical Lombok issue.

The original failure was caused by missing
annotation processing configuration.

The current application has already been corrected
and compiled successfully.
"""
    }

    proposal = agent.propose(
        build_result,
        build_analysis
    )

    print("\nRepair Proposal:")
    print(proposal.model_dump_json(indent=2))

    validation = validate_repair_proposal(proposal)

    print("\nValidation Result:")
    print(validation)


if __name__ == "__main__":
    main()