from shopping_agent import agent
from langchain_groq import ChatGroq

judge_llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0
)

query = "organic honey under $20"

# "show my order history",
# "I want organic almonds",
# "I always buy organic products"

result = agent.invoke({
    "messages": [
        {
            "role": "user",
            "content": query
        }
    ]
})

response = result["messages"][-1].content

judge_prompt = f"""
You are evaluating a shopping assistant.

User Query:
{query}

Agent Response:
{response}

Score from 1-10 for:

1. Relevance
2. Correctness
3. Format Compliance

IMPORTANT:
Return ONLY valid JSON.
Do not explain.
Do not think aloud.
Do not add markdown.
Do not add any text before or after the JSON.

Example:

{{
    "relevance": 10,
    "correctness": 10,
    "format_compliance": 10
}}
"""

evaluation = judge_llm.invoke(judge_prompt)

print(evaluation.content)