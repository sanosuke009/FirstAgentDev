from langgraph.graph import StateGraph, START, END
from agents.build_failure_analyzer import BuildFailureAnalyzer
from llm.gemini_client import GeminiClient

from orchestrator.state import AgentState
from agents.architect_agent import ArchitectAgent
from utils.maven_runner import run_maven


def architect_node(state: AgentState):

    agent = ArchitectAgent()

    architecture = agent.run(state["requirement"])

    return {
        "architecture": architecture.model_dump(),
        "status": "ARCHITECTURE_COMPLETED"
    }

def maven_validation_node(state: AgentState):

    result = run_maven(
        project_dir="generated/employee-app",
        goals=("clean", "compile")
    )

    return {
        "build_result": result,
        "status": (
            "BUILD_SUCCESS"
            if result["status"] == "SUCCESS"
            else "BUILD_FAILED"
        )
    }

def route_build(state: AgentState):

    if state["build_result"]["status"] == "SUCCESS":
        return "success"

    return "failure"


def success_node(state: AgentState):
    return {"status": "PIPELINE_SUCCESS"}


def failure_node(state: AgentState):
    return {"status": "PIPELINE_FAILED"}

def build_failure_analysis_node(state: AgentState):

    analyzer = BuildFailureAnalyzer(GeminiClient())

    analysis = analyzer.analyze(
        state["build_result"]
    )

    return {
        "build_analysis": analysis,
        "status": "BUILD_ANALYZED"
    }


def build_graph():
    workflow = StateGraph(AgentState)

    workflow.add_node("architect", architect_node)
    workflow.add_node("maven_validation", maven_validation_node)
    workflow.add_node("success", success_node)
    workflow.add_node("failure", failure_node)
    workflow.add_node(
        "build_failure_analysis",
        build_failure_analysis_node
    )

    workflow.add_edge(START, "architect")
    workflow.add_edge("architect", "maven_validation")
    workflow.add_edge(
        "build_failure_analysis",
        "failure"
    )

    workflow.add_conditional_edges(
        "maven_validation",
        route_build,
        {
            "success": "success",
            "failure": "build_failure_analysis"
        }
    )

    workflow.add_edge("success", END)
    workflow.add_edge("failure", END)

    return workflow.compile()