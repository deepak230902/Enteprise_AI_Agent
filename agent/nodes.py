from google import genai
from tools.sql_tool import run_sql_agent
from tools.rag_tool import run_contract_agent

def planner_node(state):

    question = state["question"]
    history = state.get("history", "")
    client = state["client"]

    planner_prompt = f"""
    You are an AI agent that can use tools.

    Available tools:
    SQL → query the company database
    RAG → check company policies or contracts

    Previous steps:
    {history}

    User Question:
    {question}

    Decide the next action.

    Respond with ONE of these:

    ACTION: SQL
    ACTION: RAG
    ACTION: FINISH
    """

    response = client.models.generate_content(
        model="gemini-3-flash-preview",
        contents=planner_prompt
    )

    action = response.text.strip()
    print("PLANNER ACTION:", action)
    return {**state, "action": action}


def tool_executor_node(state):

    action = state["action"]
    question = state["question"]
    client = state["client"]
    schema = state["schema"]
    db = state["db"]
    contract = state["contract"]

    if "SQL" in action:

        result = run_sql_agent(question, client, schema)

    elif "RAG" in action:

        result = run_contract_agent(question, contract, db, client)

    else:
        return {**state}

    history = state.get("history", "")
    history += f"\nAction: {action}\nObservation: {result}\n"
    print("TOOL EXECUTED:", action)
    print("OBSERVATION:", result)
    return {**state, "history": history}


def finish_node(state):

    client = state["client"]
    question = state["question"]
    history = state["history"]

    prompt = f"""
    Use the following reasoning steps to answer the question.

    Question:
    {question}

    Agent history:
    {history}

    Provide the final answer.
    """

    response = client.models.generate_content(
        model="gemini-3-flash-preview",
        contents=prompt
    )

    return {**state, "answer": response.text}


def router_node(state):

    question = state["question"]
    client = state["client"]
    router_prompt = f"""
    Decide which tool should answer this question.

    Tools:
    SQL → database / orders / inventory / suppliers
    RAG → policies / contracts / compliance

    Question:
    {question}

    Respond with ONLY:
    SQL or RAG
    """

    response = client.models.generate_content(
        model="gemini-3-flash-preview",
        contents=router_prompt
    )

    decision = response.text.strip()

    if "SQL" in decision:
        return {**state,"next": "sql_node"}

    return {**state,"next": "rag_node"}

def sql_node(state):

    question = state["question"]
    client = state["client"]
    schema = state["schema"]

    result = run_sql_agent(question, client, schema)

    return {
        **state,"answer": result,
        # "next": "end"
    }


def rag_node(state):

    question = state["question"]
    contract = state["contract"]
    db = state["db"]
    client = state["client"]

    result = run_contract_agent(question, contract, db, client)

    return {
        **state,"answer": result
    }