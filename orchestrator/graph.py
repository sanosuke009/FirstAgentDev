from langgraph.graph import StateGraph, START, END
from agents.build_failure_analyzer import BuildFailureAnalyzer
from llm.gemini_client import GeminiClient

from orchestrator.state import AgentState
from agents.architect_agent import ArchitectAgent
from utils.maven_runner import run_maven

from agents.repair_agent import RepairAgent
from utils.repair_validator import validate_repair_proposal
from utils.repair_applier import apply_repair, rollback_repair

REPAIR_PROJECT = "employee-app-repair-test"
MAX_REPAIR_ATTEMPTS = 2


def repair_proposal_node(state: AgentState):

    agent = RepairAgent(GeminiClient())

    proposal = agent.propose(
        state["build_result"],
        state["build_analysis"],
        project_dir=REPAIR_PROJECT
    )

    return {
        "repair_proposal": proposal,
        "repair_attempts": state.get("repair_attempts", 0) + 1,
        "status": "REPAIR_PROPOSED"
    }


def repair_validation_node(state: AgentState):

    result = validate_repair_proposal(
        state["repair_proposal"],
        project_dir=REPAIR_PROJECT
    )

    return {
        "repair_validation": result,
        "status": (
            "REPAIR_VALID"
            if result["valid"] and result["repair_count"] > 0
            else "REPAIR_REJECTED"
        )
    }


def route_repair_validation(state: AgentState):

    if state["repair_validation"]["valid"] and \
       state["repair_validation"]["repair_count"] > 0:
        return "apply"

    return "failure"


def repair_application_node(state: AgentState):

    result = apply_repair(
        state["repair_proposal"],
        project_dir=REPAIR_PROJECT
    )

    return {
        "repair_result": result,
        "status": result["status"]
    }


def route_repair_application(state: AgentState):

    if state["repair_result"]["status"] == "APPLIED":
        return "revalidate"

    return "failure"

def maven_revalidation_node(state: AgentState):

    result = run_maven(
        project_dir=f"generated/{REPAIR_PROJECT}",
        goals=("clean", "compile")
    )

    if result["status"] != "SUCCESS":
        rollback_repair(
            state["repair_result"]["originals"]
        )

    return {
        "build_result": result,
        "status": (
            "REPAIR_SUCCESS"
            if result["status"] == "SUCCESS"
            else "REPAIR_FAILED"
        )
    }


def architect_node(state: AgentState):

    agent = ArchitectAgent()

    architecture = agent.run(state["requirement"])

    return {
        "architecture": architecture.model_dump(),
        "status": "ARCHITECTURE_COMPLETED"
    }

def maven_validation_node(state: AgentState):

    result = run_maven(
        project_dir=f"generated/{REPAIR_PROJECT}",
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

def route_revalidation(state: AgentState):

    if state["build_result"]["status"] == "SUCCESS":
        return "success"

    if state.get("repair_attempts", 0) < MAX_REPAIR_ATTEMPTS:
        return "analyze"

    return "failure"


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
    workflow.add_node("repair_proposal", repair_proposal_node)
    workflow.add_node("repair_validation", repair_validation_node)
    workflow.add_node("repair_application", repair_application_node)
    workflow.add_node("maven_revalidation", maven_revalidation_node)

    workflow.add_edge(START, "architect")
    workflow.add_edge("architect", "maven_validation")
    workflow.add_edge(
        "build_failure_analysis",
        "repair_proposal"
    )
    workflow.add_edge(
        "repair_proposal",
        "repair_validation"
    )

    workflow.add_conditional_edges(
        "repair_validation",
        route_repair_validation,
        {
            "apply": "repair_application",
            "failure": "failure"
        }
    )

    workflow.add_conditional_edges(
        "repair_application",
        route_repair_application,
        {
            "revalidate": "maven_revalidation",
            "failure": "failure"
        }
    )

    workflow.add_conditional_edges(
        "maven_validation",
        route_build,
        {
            "success": "success",
            "failure": "build_failure_analysis"
        }
    )

    workflow.add_conditional_edges(
        "maven_revalidation",
        route_revalidation,
        {
            "success": "success",
            "analyze": "build_failure_analysis",
            "failure": "failure"
        }
    )

    workflow.add_edge("success", END)
    workflow.add_edge("failure", END)

    return workflow.compile()