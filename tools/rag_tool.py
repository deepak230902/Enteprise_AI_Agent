def run_contract_agent(question, contract_text, db, client):

    docs = db.similarity_search(question, k=3)

    if not docs:
        policy_context = "No company policies found."
    else:
        policy_context = "\n\n".join([doc.page_content for doc in docs])

    prompt = f"""
    You are an enterprise contract compliance auditor.

    User Question:
    {question}

    Company Policies:
    {policy_context}

    Supplier Contract:
    {contract_text[:4000]}

    Answer clearly and explain reasoning.
    """

    response = client.models.generate_content(
        model="gemini-3-flash-preview",
        contents=prompt
    )

    return response.text