from langgraph.graph import StateGraph, START, END

from orchestrator.state import AgentState
from agents.architect_agent import ArchitectAgent


def architect_node(state: AgentState):

    agent = ArchitectAgent()

    architecture = agent.run(state["requirement"])

    return {
        "architecture": architecture.model_dump(),
        "status": "ARCHITECTURE_COMPLETED"
    }


def build_graph():

    workflow = StateGraph(AgentState)

    workflow.add_node("architect", architect_node)

    workflow.add_edge(START, "architect")
    workflow.add_edge("architect", END)

    return workflow.compile()