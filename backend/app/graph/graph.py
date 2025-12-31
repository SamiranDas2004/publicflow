from langgraph.graph import StateGraph, END
from app.graph.state import AgentState
from app.graph.nodes import (
    analyze_content_node,
    fetch_user_context_node,
    content_generation_node,
    human_approval_node,
    regeneration_node,
    posting_node
)


def should_fetch_context(state: AgentState) -> str:
    """Decide if we need to fetch user context"""
    return "fetch_context" if state["needs_user_data"] else "generate"


def approval_decision(state: AgentState) -> str:
    """Handle approval decision logic"""
    if state["approved"] is True:
        return "post"
    elif state["approved"] is False:
        return "regenerate"
    else:
        return "waiting"  # Still waiting for approval


def create_social_media_graph():
    """Create the LangGraph workflow for social media posting"""
    
    workflow = StateGraph(AgentState)
    
    # Add nodes
    workflow.add_node("analyze", analyze_content_node)
    workflow.add_node("fetch_context", fetch_user_context_node)
    workflow.add_node("generate", content_generation_node)
    workflow.add_node("approve", human_approval_node)
    workflow.add_node("regenerate", regeneration_node)
    workflow.add_node("post", posting_node)
    
    # Define the flow
    workflow.set_entry_point("analyze")
    
    # Conditional: fetch context or go directly to generate
    workflow.add_conditional_edges(
        "analyze",
        should_fetch_context,
        {
            "fetch_context": "fetch_context",
            "generate": "generate"
        }
    )
    
    # After fetching context, generate content
    workflow.add_edge("fetch_context", "generate")
    
    # After generation, go to approval
    workflow.add_edge("generate", "approve")
    
    # Conditional: approved -> post, rejected -> regenerate, waiting -> end
    workflow.add_conditional_edges(
        "approve",
        approval_decision,
        {
            "post": "post",
            "regenerate": "regenerate",
            "waiting": END
        }
    )
    
    # After regeneration, generate new content
    workflow.add_edge("regenerate", "generate")
    
    # After posting, end
    workflow.add_edge("post", END)
    
    return workflow.compile()


# Global graph instance
social_media_graph = create_social_media_graph()