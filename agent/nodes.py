from google import genai
from tools.sql_tool import run_sql_agent
from tools.rag_tool import run_contract_agent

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