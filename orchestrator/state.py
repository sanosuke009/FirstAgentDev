from typing import TypedDict


class AgentState(TypedDict):
    requirement: str
    architecture: str
    status: str