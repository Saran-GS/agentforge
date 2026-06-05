from typing import TypedDict, List
from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage

# Import your real agents
from agents.pm_agent import PMAgent
from agents.architect_agent import ArchitectAgent
from agents.developer_agent import DeveloperAgent
from agents.reviewer_agent import ReviewerAgent
from agents.tester_agent import TesterAgent

# ─────────────────────────────────────────
# 1. DEFINE SHARED STATE
# Every agent reads from and writes to this
# ─────────────────────────────────────────
class AgentState(TypedDict):
    task: str
    pm_output: str
    arch_output: str
    dev_output: str
    review_output: str
    test_output: str
    status: str
    current_agent: str
    review_attempts: int
    messages: List[str]


# ─────────────────────────────────────────
# 2. NODE FUNCTIONS (one per agent)
# Each function receives state, runs agent,
# returns updated state
# ─────────────────────────────────────────
def run_pm(state: AgentState) -> AgentState:
    """PM Agent breaks the task into subtasks."""
    print("\n🤖 [Orchestrator] → Routing to PM Agent...")
    pm = PMAgent()
    output = pm.breakdown(state["task"])
    return {
        **state,
        "pm_output": output,
        "current_agent": "architect",
        "messages": state["messages"] + [f"[PM]: {output[:100]}..."]
    }


def run_architect(state: AgentState) -> AgentState:
    """Architect designs system based on PM output."""
    print("\n🤖 [Orchestrator] → Routing to Architect Agent...")
    architect = ArchitectAgent()
    output = architect.design(state["pm_output"])
    return {
        **state,
        "arch_output": output,
        "current_agent": "developer",
        "messages": state["messages"] + [f"[Architect]: {output[:100]}..."]
    }


def run_developer(state: AgentState) -> AgentState:
    """Developer writes code based on architecture."""
    print("\n🤖 [Orchestrator] → Routing to Developer Agent...")
    developer = DeveloperAgent()
    # Pass architect output as context for RAG-awareness
    output = developer.code(
        task=state["pm_output"],
        context=state["arch_output"]
    )
    return {
        **state,
        "dev_output": output,
        "current_agent": "reviewer",
        "messages": state["messages"] + [f"[Developer]: {output[:100]}..."]
    }


def run_reviewer(state: AgentState) -> AgentState:
    """Reviewer checks code quality — PASS or FAIL."""
    print("\n🤖 [Orchestrator] → Routing to Reviewer Agent...")
    reviewer = ReviewerAgent()
    output = reviewer.review(state["dev_output"])
    attempts = state.get("review_attempts", 0)

    # Decide next step based on verdict
    if "PASS" in output:
        next_agent = "tester"
    else:
        if attempts < 2:
            next_agent = "developer"  # retry
            attempts += 1
            print(f"⚠️  [Reviewer] FAIL — sending back to Developer (attempt {attempts})")
        else:
            next_agent = "tester"  # give up retrying
            print("⚠️  [Reviewer] Max retries reached — proceeding to Tester")

    return {
        **state,
        "review_output": output,
        "current_agent": next_agent,
        "review_attempts": attempts,
        "messages": state["messages"] + [f"[Reviewer]: {output[:100]}..."]
    }


def run_tester(state: AgentState) -> AgentState:
    """Tester writes and runs tests for the code."""
    print("\n🤖 [Orchestrator] → Routing to Tester Agent...")
    tester = TesterAgent()
    output = tester.test(state["dev_output"])
    return {
        **state,
        "test_output": output,
        "status": "completed",
        "current_agent": "done",
        "messages": state["messages"] + [f"[Tester]: {output[:100]}..."]
    }


# ─────────────────────────────────────────
# 3. ROUTING FUNCTION
# Decides where to go after Reviewer
# ─────────────────────────────────────────
def route_after_review(state: AgentState) -> str:
    """
    Conditional router — called after reviewer runs.
    Returns the name of the next node.
    """
    if state["current_agent"] == "developer":
        return "developer"  # retry
    else:
        return "tester"     # proceed


# ─────────────────────────────────────────
# 4. BUILD THE GRAPH
# ─────────────────────────────────────────
def build_pipeline() -> StateGraph:
    """Builds and compiles the LangGraph pipeline."""
    graph = StateGraph(AgentState)

    # Add all agent nodes
    graph.add_node("pm", run_pm)
    graph.add_node("architect", run_architect)
    graph.add_node("developer", run_developer)
    graph.add_node("reviewer", run_reviewer)
    graph.add_node("tester", run_tester)

    # Set entry point
    graph.set_entry_point("pm")

    # Add fixed edges
    graph.add_edge("pm", "architect")
    graph.add_edge("architect", "developer")
    graph.add_edge("developer", "reviewer")

    # Add conditional edge after reviewer
    graph.add_conditional_edges(
        "reviewer",
        route_after_review,
        {
            "developer": "developer",  # FAIL → retry
            "tester": "tester"         # PASS → proceed
        }
    )

    # Tester is the final node
    graph.add_edge("tester", END)

    return graph.compile()


# ─────────────────────────────────────────
# 5. PUBLIC FUNCTION
# This is what FastAPI will call
# ─────────────────────────────────────────
def run_pipeline(task: str) -> AgentState:
    """
    Main entry point. Takes a task string,
    runs all agents, returns final state.
    """
    pipeline = build_pipeline()

    initial_state: AgentState = {
        "task": task,
        "pm_output": "",
        "arch_output": "",
        "dev_output": "",
        "review_output": "",
        "test_output": "",
        "status": "running",
        "current_agent": "pm",
        "review_attempts": 0,
        "messages": []
    }

    print("\n" + "="*60)
    print(f"🚀 PIPELINE STARTED")
    print(f"📋 Task: {task}")
    print("="*60)

    result = pipeline.invoke(initial_state)

    print("\n" + "="*60)
    print("✅ PIPELINE COMPLETED")
    print("="*60)

    return result