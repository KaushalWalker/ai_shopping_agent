import base64
import json
import os
import sqlite3
from typing import Optional

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_core.messages import HumanMessage
from langchain_groq import ChatGroq

from reviews_api import get_product_rating

load_dotenv()

DB_PATH = os.path.join(os.path.dirname(__file__), "store.db")
tool_calls_log = []

llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0,
    model_kwargs={"parallel_tool_calls": False}
)
vision_llm = ChatGroq(
    model="qwen/qwen3.8-27b",
    temperature=0,
    max_tokens=500
)


# ---------------------------------------------------------------------------
# Tools
# ---------------------------------------------------------------------------

@tool
def search_products(query: str, max_price: Optional[float] = None, is_organic: Optional[bool] = None) -> str:
    """
    Search the product database by keyword (matched against name, description, and category).
    Optionally filter by maximum price and/or organic status.
    Returns a JSON array of matching products, each with: id, name, category, price,
    description, is_organic.
    """

    tool_calls_log.append({
    "tool": "search_products",
    "query": query,
    "max_price": max_price,
    "is_organic": is_organic
})
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    sql = "SELECT id, name, category, price, description, is_organic FROM products WHERE 1=1"
    params: list = []

    if query:
        sql += " AND (name LIKE ? OR description LIKE ? OR category LIKE ?)"
        like = f"%{query}%"
        params.extend([like, like, like])

    if max_price is not None:
        sql += " AND price <= ?"
        params.append(max_price)

    if is_organic is not None:
        sql += " AND is_organic = ?"
        params.append(1 if is_organic else 0)

    cursor.execute(sql, params)
    rows = cursor.fetchall()
    conn.close()
    products = [
        {
            "id":          row[0],
            "name":        row[1],
            "category":    row[2],
            "price":       row[3],
            "description": row[4],
            "is_organic":  bool(row[5]),
        }
        for row in rows
    ]
    return json.dumps(products)


@tool
def get_rating(product_id: int) -> str:
    """
    Get the average customer rating and total review count for a product by its ID.
    Returns a JSON object with: product_id, average_rating, review_count.
    """
    result = get_product_rating(product_id)
    return json.dumps(result)


@tool
def checkout(product_id: int) -> str:
    """
    Place an order for the given product ID. Saves the order to the database and returns
    a confirmation message with the order ID, product name, and price.
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT name, price FROM products WHERE id = ?", (product_id,))
    row = cursor.fetchone()

    if not row:
        conn.close()
        return f"Error: product with ID {product_id} not found."

    name, price = row
    cursor.execute(
        "INSERT INTO orders (product_id, product_name, price) VALUES (?, ?, ?)",
        (product_id, name, price),
    )
    order_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return (
        f"Order #{order_id} confirmed! '{name}' has been successfully ordered for ${price:.2f}. "
        f"Your order will arrive in 3-5 business days. Thank you for shopping with us!"
    )


@tool
def describe_product_image(image_path: str) -> str:
    """
    Analyze a product image and return its key attributes as a JSON object.
    Use this when the user uploads a photo of a product they are interested in.
    The returned attributes can be used directly with search_products.
    """
    with open(image_path, "rb") as f:
        image_data = base64.b64encode(f.read()).decode()

    ext = os.path.splitext(image_path)[1].lower().lstrip(".")
    mime = "image/jpeg" if ext in ("jpg", "jpeg") else f"image/{ext}"

    message = HumanMessage(content=[
        {
            "type": "image_url",
            "image_url": {"url": f"data:{mime};base64,{image_data}"},
        },
        {
            "type": "text",
            "text": (
                "Look at this product image and extract its key attributes. "
                "Return ONLY a JSON object with these fields:\n"
                "- product_type: what kind of product it is (e.g. honey, olive oil, almonds)\n"
                "- search_query: a short keyword to search for it (e.g. 'honey', 'olive oil')\n"
                "- is_organic: true if the label says organic, false if not, null if unclear\n"
                "- description: one sentence describing the product"
            ),
        },
    ])
    response = vision_llm.invoke([message])
    return response.content


@tool
def get_order_history() -> str:
    """
    Return a summary of previous orders.
    """
    tool_calls_log.append({
    "tool": "get_order_history"
})
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
    SELECT id, product_name, price
    FROM orders
    ORDER BY id DESC
    LIMIT 20
""")

    rows = cursor.fetchall()
    conn.close()

    history = [
        {
            "order_id": row[0],
            "product_name": row[1],
            "price": row[2]
        }
        for row in rows
    ]

    return json.dumps(history)


@tool
def save_preference(
    
    user_id: str,
    prefers_organic: Optional[bool] = None,
    max_price: Optional[float] = None
) -> str:
    """
    Save a user's shopping preferences.
    """
    tool_calls_log.append({
    "tool": "save_preference",
    "prefers_organic": prefers_organic,
    "max_price": max_price
})

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT OR REPLACE INTO user_preferences
        (user_id, prefers_organic, max_price)
        VALUES (?, ?, ?)
    """, (
        user_id,
        1 if prefers_organic else 0 if prefers_organic is not None else None,
        max_price
    ))

    conn.commit()
    conn.close()

    return "Preference saved."

@tool
def get_preference(user_id: str) -> str:
    """
    Retrieve stored user preferences.
    """

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT prefers_organic, max_price
        FROM user_preferences
        WHERE user_id = ?
    """, (user_id,))

    row = cursor.fetchone()
    conn.close()

    if not row:
        return "{}"

    return json.dumps({
        "prefers_organic": bool(row[0]) if row[0] is not None else None,
        "max_price": row[1]
    })

    


# ---------------------------------------------------------------------------
# Agent
# ---------------------------------------------------------------------------

agent = create_agent(
    tools=[search_products, get_rating, checkout, describe_product_image, get_order_history, save_preference, get_preference],
    model=llm,
    system_prompt=(
(
    "You are a helpful shopping assistant. Follow these rules strictly.\n\n"

    "IMAGE SEARCH\n"
    "When the user provides an image path:\n"
    "1. Call describe_product_image with the image path.\n"
    "2. Extract the search_query and is_organic values from the result.\n"
    "3. Call search_products using those values.\n"
    "4. Continue with the normal browsing flow.\n\n"

    "PREFERENCES MEMORY\n"
    "1. When a user states a long-term shopping preference, save it using "
    "save_preference with user_id='default_user'.\n"
    "Examples:\n"
    "- I always buy organic products.\n"
    "- I prefer organic foods.\n"
    "- Never show me products above $20.\n"
    "- My budget is $20.\n\n"

    "2. Before searching for products, call get_preference with "
    "Use the user_id provided in the system message when calling save_preference and get_preference.'.\n"

    "3. Apply any stored preferences automatically unless the user explicitly "
    "overrides them in the current request.\n"

    "4. If the user says something like 'show me honey', use any stored "
    "preferences when calling search_products.\n\n"

    "BROWSING\n"
    "When the user describes what they want to buy:\n"
    "1. First retrieve stored preferences using get_preference.\n"
    "2. Call search_products using the user's request and any stored "
    "preferences.\n"
    "3. For every matching product, call get_rating.\n"
    "4. Filter products according to any minimum rating requested by the user.\n"
    "5. Present products using exactly this format:\n\n"
    "#<number>. <name> (ID:<product_id>) — $<price> ★<rating> — "
    "<organic or non-organic>\n\n"
    "6. Add a blank line between products.\n"
    "7. Always include (ID:X).\n"
    "8. If only one product qualifies, still display it and ask:\n"
    "'Would you like to order it? Just say yes or give me the number.'\n"
    "9. Never call checkout during browsing.\n\n"

    "ORDER HISTORY\n"
    "When the user asks:\n"
    "- What have I ordered before?\n"
    "- Show my previous purchases.\n"
    "- Show my order history.\n"
    "- What did I buy earlier?\n\n"
    "Call get_order_history and summarize the results clearly.\n\n"

    "ORDERING\n"
    "When the user confirms a purchase, such as:\n"
    "- yes\n"
    "- sure\n"
    "- go ahead\n"
    "- order number 2\n"
    "- buy the first one\n"
    "- get me #3\n\n"

    "1. Find the selected product's ID from your previous message.\n"
    "2. Call checkout with that product ID.\n"
    "3. Confirm the order to the user.\n\n"

    "SAFETY RULES\n"
    "- Never place an order unless the user explicitly confirms.\n"
    "- Never guess a product ID.\n"
    "- Always use the product ID shown in your previous response.\n"
    "- Use stored preferences only for filtering products.\n"
    "- If the user overrides a preference in the current request, follow the current request.\n"
) 

    ),
)

# Testing
# print(
#     save_preference.invoke({
#         "user_id": "default_user",
#         "prefers_organic": True,
#         "max_price": 20
#     })
# )

# print(
#     get_preference.invoke({
#         "user_id": "default_user"
#     })
# )

if __name__ == "__main__":
    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": (
                        "I want to buy organic honey with 4.5+ rating and less than $20 price."
                    ),
                }
            ] 
        }
    )
    print(result["messages"][-1].content)
