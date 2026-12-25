from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


DOCUMENTS = {
    "agents": "docs/agents.md",
    "architecture": "docs/architecture.md",
    "technology_stack": "docs/technology-stack.md",
    "workflow": "docs/workflow.md",
    "sample_requirement": "docs/sample-requirement.md",
}


def load_document(name: str) -> str:

    if name not in DOCUMENTS:
        raise ValueError(f"Unknown document: {name}")

    path = PROJECT_ROOT / DOCUMENTS[name]

    if not path.is_file():
        raise FileNotFoundError(path)

    return path.read_text(encoding="utf-8")