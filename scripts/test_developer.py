import json
from pathlib import Path

from agents.developer_agent import DeveloperAgent
from utils.file_writer import save_generated_files


def main():

    architecture_file = Path("generated/architecture.json")

    if not architecture_file.exists():
        raise FileNotFoundError(
            "Architecture JSON not found. Run the Architect Agent first."
        )

    architecture = json.loads(
        architecture_file.read_text(encoding="utf-8")
    )

    print("Starting Developer Agent...")

    agent = DeveloperAgent()

    project = agent.run(architecture)

    print(f"Generated {len(project.files)} files")

    save_generated_files(project)

    print("Developer Agent completed successfully.")


if __name__ == "__main__":
    main()