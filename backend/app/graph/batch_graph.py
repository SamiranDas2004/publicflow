from langgraph.graph import StateGraph, END
from app.graph.batch_state import BatchPostState
from app.graph.batch_nodes import (
    generate_post_node,
    human_approval_node,
    handle_approval_node,
    handle_rejection_node,
    schedule_queue_node
)


def should_continue_generating(state: BatchPostState) -> str:
    """Check if we should continue generating posts"""
    if state.get('error'):
        return "error"
    if state['batch_complete']:
        return "schedule"
    return "generate"


def approval_decision(state: BatchPostState) -> str:
    """Route based on approval decision"""
    if state['approved'] is True:
        return "approved"
    elif state['approved'] is False:
        return "rejected"
    else:
        return "waiting"


def create_batch_post_graph():
    """Create LangGraph workflow for sequential batch post generation"""
    
    workflow = StateGraph(BatchPostState)
    
    # Add nodes
    workflow.add_node("generate", generate_post_node)
    workflow.add_node("approve", human_approval_node)
    workflow.add_node("handle_approval", handle_approval_node)
    workflow.add_node("handle_rejection", handle_rejection_node)
    workflow.add_node("schedule", schedule_queue_node)
    
    # Set entry point
    workflow.set_entry_point("generate")
    
    # After generation, go to approval
    workflow.add_edge("generate", "approve")
    
    # Conditional routing after approval
    workflow.add_conditional_edges(
        "approve",
        approval_decision,
        {
            "approved": "handle_approval",
            "rejected": "handle_rejection",
            "waiting": END  # Wait for user input
        }
    )
    
    # After handling approval, check if we should continue
    workflow.add_conditional_edges(
        "handle_approval",
        should_continue_generating,
        {
            "generate": "generate",  # Generate next post
            "schedule": "schedule",  # All posts approved, schedule them
            "error": END
        }
    )
    
    # After rejection, regenerate same post
    workflow.add_edge("handle_rejection", "generate")
    
    # After scheduling, end
    workflow.add_edge("schedule", END)
    
    return workflow.compile()


# Global graph instance
batch_post_graph = create_batch_post_graph()
