from shopping_agent import agent, tool_calls_log

TEST_CASES = [

    {
        "query": "organic honey under $20",
        "expected_tool": "search_products",
        "expected_max_price": 20,
        "expected_is_organic": True
    },

    {
        "query": "show my order history",
        "expected_tool": "get_order_history"
    },

    {
        "query": "I always buy organic products",
        "expected_tool": "save_preference"
    }
]

for test in TEST_CASES:

    tool_calls_log.clear()

    agent.invoke({
        "messages": [
            {
                "role": "user",
                "content": test["query"]
            }
        ]
    })

    call = tool_calls_log[0]

    assert call["tool"] == test["expected_tool"]

    if "expected_max_price" in test:
        assert call["max_price"] == test["expected_max_price"]

    if "expected_is_organic" in test:
        assert call["is_organic"] == test["expected_is_organic"]

    print(f"PASS: {test['query']}")