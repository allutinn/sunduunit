from typing import TypedDict

from langgraph.graph import StateGraph, END

from src.suduuni.agents.common.inject_metadata_decorator import inject_metadata
from src.suduuni.agents.common.create_flow_diagram import create_flow_diagram
from src.suduuni.agents.common.run_agent import run_agent

from src.suduuni.agents.careers_page_finder_agent.utils.state import CareersPageFinderAgentState


@inject_metadata()
def enter_site_node(state: CareersPageFinderAgentState, config) -> CareersPageFinderAgentState:
    print("EXEC CONTEXT:", state["_exec"])
    return state
    

def extract_links_node(state: CareersPageFinderAgentState) -> CareersPageFinderAgentState:
    pass


def llm_decide_from_links_node(state: CareersPageFinderAgentState) -> CareersPageFinderAgentState:
    pass

def llm_decide_careers_page_node(state: CareersPageFinderAgentState) -> CareersPageFinderAgentState:
    pass


def navigate_next_node(state: CareersPageFinderAgentState) -> CareersPageFinderAgentState:
    pass


def llm_decide_unvisited_links_node(state: CareersPageFinderAgentState) -> CareersPageFinderAgentState:
    pass


def careers_page_found_node(state: CareersPageFinderAgentState) -> CareersPageFinderAgentState:
    pass


def careers_page_not_found_node(state: CareersPageFinderAgentState) -> CareersPageFinderAgentState:
    pass


def llm_decide_from_links_router(state: CareersPageFinderAgentState) -> str:
    last_decision = state['link_decisions'][-1]
    if last_decision['decision'] == 'CHECK_SITE':
        return 'CHECK_SITE'
    if last_decision['decision'] == 'NAVIGATE_NEXT':
        return 'NAVIGATE_NEXT'
    if last_decision['decision'] == 'NO_APPLICABLE_LINKS':
        return 'NO_APPLICABLE_LINKS'


def llm_decide_careers_page_router(state: CareersPageFinderAgentState) -> str:
    last_decision = state['content_decisions'][-1]
    decision = last_decision['decision']
    payload = last_decision['payload']

    if decision == 'SUCCESS' and payload == 'COMPLETE':
        return 'SUCCESS:COMPLETE'
    if decision == 'SUCCESS' and payload == 'NO_OPEN_JOBS':
        return 'SUCCESS:NO_OPEN_JOBS'
    if decision == 'SUCCESS' and payload == 'NEEDS_ACTION':
        return 'SUCCESS:NEEDS_ACTION'
    if decision == 'NOT_CAREERS' and payload == 'CLOSE_TO_CAREERS':
        return 'NOT_CAREERS:CLOSE_TO_CAREERS'
    if decision == 'NOT_CAREERS' and payload == 'LOST':
        return 'NOT_CAREERS:LOST'


def llm_decide_unvisited_links_router(state: CareersPageFinderAgentState) -> str:
    last_decision = state['link_history_decisions'][-1]
    decision = last_decision['decision']

    if decision == 'NO_APPLICABLE_LINKS_IN_HISTORY':
        return 'NO_APPLICABLE_LINKS_IN_HISTORY'
    if decision == 'NAVIGATE_LINK_FROM_HISTORY':
        return 'NAVIGATE_LINK_FROM_HISTORY'


def build_graph():
    graph = StateGraph(CareersPageFinderAgentState)

    # Nodes
    graph.add_node("enter_site_node", enter_site_node)
    graph.add_node("extract_links_node", extract_links_node)
    graph.add_node("llm_decide_from_links_node", llm_decide_from_links_node)
    graph.add_node("llm_decide_careers_page_node", llm_decide_careers_page_node)
    graph.add_node("navigate_next_node", navigate_next_node)
    graph.add_node("llm_decide_unvisited_links_node", llm_decide_unvisited_links_node)
    graph.add_node("careers_page_found_node", careers_page_found_node)
    graph.add_node("careers_page_not_found_node", careers_page_not_found_node)

    # Entry point
    graph.set_entry_point("enter_site_node")

    # Regular edges
    graph.add_edge("enter_site_node", "extract_links_node")
    graph.add_edge("extract_links_node", "llm_decide_from_links_node")
    graph.add_edge("navigate_next_node", "extract_links_node")

    # Conditional edges from llm_decide_from_links_node
    graph.add_conditional_edges(
        "llm_decide_from_links_node",
        llm_decide_from_links_router,
        {
            "CHECK_SITE": "llm_decide_careers_page_node",
            "NAVIGATE_NEXT": "navigate_next_node",
            "NO_APPLICABLE_LINKS": "llm_decide_unvisited_links_node",
        }
    )

    # Conditional edges from llm_decide_careers_page_node
    graph.add_conditional_edges(
        "llm_decide_careers_page_node",
        llm_decide_careers_page_router,
        {
            "SUCCESS:COMPLETE": "careers_page_found_node",
            "SUCCESS:NO_OPEN_JOBS": "careers_page_found_node",
            "SUCCESS:NEEDS_ACTION": "careers_page_found_node",
            "NOT_CAREERS:CLOSE_TO_CAREERS": "extract_links_node",
            "NOT_CAREERS:LOST": "llm_decide_unvisited_links_node",
        }
    )

    # Conditional edges from llm_decide_unvisited_links_node
    graph.add_conditional_edges(
        "llm_decide_unvisited_links_node",
        llm_decide_unvisited_links_router,
        {
            "NO_APPLICABLE_LINKS_IN_HISTORY": "careers_page_not_found_node",
            "NAVIGATE_LINK_FROM_HISTORY": "navigate_next_node",
        }
    )

    # Terminal edges
    graph.add_edge("careers_page_found_node", END)
    graph.add_edge("careers_page_not_found_node", END)

    return graph.compile()

def run():
    run_agent(build_graph=build_graph, initial_state={})

def build_diagram():
    create_flow_diagram(build_graph=build_graph, agent_name='careers_page_finder_agent')

if __name__ == "__main__":
    #run()
    build_diagram()