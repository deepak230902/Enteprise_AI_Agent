from google import genai
from sql_tool import run_sql_query


def format_sql_result(result):

    if "error" in result:
        return f"SQL Error: {result['error']}"

    columns = result["columns"]
    rows = result["rows"]

    table = " | ".join(columns) + "\n"
    table += "-" * 50 + "\n"

    for row in rows:
        table += " | ".join(str(cell) for cell in row) + "\n"

    return table


def run_sql_agent(question, client, schema):

    sql_prompt = f"""
    You are an expert PostgreSQL analyst.

    Using the schema below write SQL to answer the question.

    Return ONLY SQL.

    Schema:
    {schema}

    Question:
    {question}
    """

    sql_response = client.models.generate_content(
        model="gemini-3-flash-preview",
        contents=sql_prompt
    )

    sql_query = sql_response.text.strip()
    sql_query = sql_query.replace("```sql", "").replace("```", "").strip()

    db_result = run_sql_query(sql_query)

    formatted_result = format_sql_result(db_result)

    analysis_prompt = f"""
    User Question:
    {question}

    SQL Query:
    {sql_query}

    Result table:
    {formatted_result}

    Explain the result clearly.
    """

    analysis_response = client.models.generate_content(
        model="gemini-3-flash-preview",
        contents=analysis_prompt
    )

    return analysis_response.text