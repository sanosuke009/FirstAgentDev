from agents.architect_agent import ArchitectAgent


def main():

    agent = ArchitectAgent()

    requirement = """
    Build an Employee Management REST API.

    Features:
    - Create employee
    - View employee
    - Update employee
    - Delete employee
    """

    print("Running Architect Agent...\n")

    result = agent.run(requirement)

    print("=== ARCHITECTURE ===")
    print(result.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
