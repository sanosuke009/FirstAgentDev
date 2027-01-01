from typing import TypedDict
from typing import Any


class AgentState(TypedDict):
    requirement: str
    architecture: dict
    status: str
    build_result: dict
    build_analysis: dict
    repair_proposal: Any
    repair_validation: dict
    repair_result: dict
    repair_attempts: int