from langgraph.graph import END, START, StateGraph

from .nodes.critic import critic
from .nodes.planner import planner
from .nodes.reader import reader
from .nodes.searcher import searcher
from .nodes.summarizer import summarizer
from .nodes.writer import writer
from .state import AgentState
from .nodes.verifier import verifier


def route_after_critic(state: AgentState) -> str:
    return "searcher" if state.get("needs_more") else "writer"


def build_graph():
    g = StateGraph(AgentState)
    g.add_node("planner", planner)
    g.add_node("searcher", searcher)
    g.add_node("reader", reader)
    g.add_node("summarizer", summarizer)
    g.add_node("critic", critic)
    g.add_node("writer", writer)
    g.add_node("verifier", verifier)

    g.add_edge(START, "planner")
    g.add_edge("planner", "searcher")
    g.add_edge("searcher", "reader")
    g.add_edge("reader", "summarizer")
    g.add_edge("summarizer", "critic")
    g.add_conditional_edges("critic", route_after_critic, ["searcher", "writer"])
    g.add_edge("writer", "verifier")
    g.add_edge("verifier", END)
    return g.compile()


graph = build_graph()

