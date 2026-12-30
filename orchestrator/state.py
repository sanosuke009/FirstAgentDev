from typing import TypedDict


class AgentState(TypedDict):
    requirement: str
    architecture: dict
    status: str
    build_result: dict
    build_analysis: dict