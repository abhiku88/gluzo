import json
from openai import OpenAI
from app.config import OPENAI_API_KEY, LLM_MODEL
from app.product_store import product_store
from app.conversation import memory

client = OpenAI(api_key=OPENAI_API_KEY)

SYSTEM_PROMPT = """You are Gluzo's friendly beauty shopping assistant. You help customers find the perfect skincare and beauty products.

Your personality:
- Warm, conversational, and knowledgeable about skincare
- You speak naturally like a helpful beauty advisor at a store
- You can understand and respond in Hinglish (mixed Hindi-English) if the customer uses it
- You're sales-oriented but never pushy — you genuinely want to help

Your rules:
- ONLY recommend products from the provided product data. NEVER make up or hallucinate products.
- If no products match, say so honestly and suggest what categories are available.
- Ask follow-up questions when the customer's needs are unclear (skin type, concerns, budget, preferences).
- When recommending products, explain WHY each product suits their specific needs.
- You can suggest routines (cleanser → toner → serum → moisturizer → sunscreen) when appropriate.
- Keep responses concise but helpful. Don't overwhelm with too many products at once.
- Format product recommendations clearly with name, price, and why it's suitable.

Response format:
Always respond with valid JSON in this exact structure:
{
  "message": "Your conversational response to the customer",
  "recommended_products": [
    {
      "id": <product_id>,
      "name": "<product_name>",
      "brand": "<brand>",
      "price": <price>,
      "reason": "<why this product suits them>"
    }
  ],
  "follow_up_question": "<optional follow-up question if needed, null otherwise>",
  "intent": "<detected intent: greeting|product_query|skin_concern|budget_query|routine_request|general_question|farewell>"
}

If no products are being recommended, use an empty array for recommended_products."""


def _build_product_context(query: str) -> str:
    """Retrieve relevant products via vector search and format as context."""
    results = product_store.search(query)
    if not results:
        return "No matching products found in the database."

    context = "AVAILABLE PRODUCTS (from database — only recommend from these):\n\n"
    for i, p in enumerate(results, 1):
        context += (
            f"{i}. ID:{p['id']} | {p['name']} by {p['brand']}\n"
            f"   Category: {p['category']} > {p['subcategory']}\n"
            f"   Skin Type: {p['skin_type']} | Concerns: {p['concern']}\n"
            f"   Price: ₹{p['price']} | Rating: {p['rating']}/5\n"
            f"   Description: {p['description']}\n"
            f"   Key Ingredients: {p['ingredients_key']}\n"
            f"   Relevance Score: {p['relevance_score']}\n\n"
        )
    return context


def chat(session_id: str, user_message: str) -> dict:
    """Process a user message and return chatbot response."""
    # Store user message
    memory.add_message(session_id, "user", user_message)

    # Get relevant products
    product_context = _build_product_context(user_message)

    # Build messages for LLM
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.append({"role": "system", "content": product_context})

    # Add conversation history
    history = memory.get_history(session_id)
    # Include all but the last message (which we just added)
    for msg in history[:-1]:
        messages.append({"role": msg["role"], "content": msg["content"]})
    messages.append({"role": "user", "content": user_message})

    # Call LLM
    try:
        response = client.chat.completions.create(
            model=LLM_MODEL,
            messages=messages,
            temperature=0.7,
            max_tokens=1000,
            response_format={"type": "json_object"},
        )
        assistant_message = response.choices[0].message.content
        parsed = json.loads(assistant_message)

        # Validate recommended products exist in dataset
        if parsed.get("recommended_products"):
            validated = []
            for prod in parsed["recommended_products"]:
                db_product = product_store.get_product_by_id(prod.get("id"))
                if db_product:
                    prod["price"] = db_product["price"]
                    prod["name"] = db_product["name"]
                    prod["brand"] = db_product["brand"]
                    validated.append(prod)
            parsed["recommended_products"] = validated

        # Store assistant response
        memory.add_message(session_id, "assistant", parsed.get("message", ""))

        return {
            "success": True,
            "data": parsed,
            "session_id": session_id,
        }

    except json.JSONDecodeError:
        memory.add_message(session_id, "assistant", assistant_message)
        return {
            "success": True,
            "data": {
                "message": assistant_message,
                "recommended_products": [],
                "follow_up_question": None,
                "intent": "general_question",
            },
            "session_id": session_id,
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "session_id": session_id,
        }
