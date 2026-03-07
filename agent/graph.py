from langgraph.graph import StateGraph, END

from agent.nodes import router_node, sql_node, rag_node

def build_agent():

    workflow = StateGraph(dict)

    # Nodes
    workflow.add_node("router", router_node)
    workflow.add_node("sql_node", sql_node)
    workflow.add_node("rag_node", rag_node)

    # Entry
    workflow.set_entry_point("router")

    # Conditional routing
    workflow.add_conditional_edges(
        "router",
        lambda state: state["next"],
        {
            "sql_node": "sql_node",
            "rag_node": "rag_node"
        }
    )

    workflow.add_edge("sql_node", END)
    workflow.add_edge("rag_node", END)

    agent = workflow.compile()

    return agent