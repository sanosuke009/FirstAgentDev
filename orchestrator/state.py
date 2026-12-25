from typing import TypedDict


class AgentState(TypedDict):
    requirement: str
    architecture: dict
    status: str