from langgraph.graph import StateGraph, END

from agent.nodes import router_node, sql_node, rag_node

from agent.nodes import planner_node, tool_executor_node, finish_node
def build_agent():

    workflow = StateGraph(dict)

    workflow.add_node("planner", planner_node)
    workflow.add_node("tool_executor", tool_executor_node)
    workflow.add_node("finish", finish_node)

    workflow.set_entry_point("planner")

    workflow.add_conditional_edges(
        "planner",
        lambda state: state["action"],
        {
            "ACTION: SQL": "tool_executor",
            "ACTION: RAG": "tool_executor",
            "ACTION: FINISH": "finish"
        }
    )

    workflow.add_edge("tool_executor", "planner")
    workflow.add_edge("finish", END)

    return workflow.compile()