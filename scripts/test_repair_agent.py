from agents.repair_agent import RepairAgent
from llm.gemini_client import GeminiClient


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
The Employee entity uses Lombok annotations,
but Maven annotation processing was not configured.
Add Lombok to maven-compiler-plugin.
"""
    }

    proposal = agent.propose(
        build_result,
        build_analysis
    )

    print(proposal.model_dump_json(indent=2))


if __name__ == "__main__":
    main()