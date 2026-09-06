from langchain_groq import ChatGroq

guardrail_llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0
)

def is_shopping_related(user_query: str) -> bool:

    prompt = f"""
    Determine whether this message is related to shopping,
    products, purchases, orders, prices, reviews, or buying.

    Message:
    {user_query}

    Answer ONLY:
    YES
    or
    NO
    """

    response = guardrail_llm.invoke(prompt)

    return "YES" in response.content.upper()