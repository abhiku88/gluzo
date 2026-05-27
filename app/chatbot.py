import json
from app.product_store import product_store
from app.conversation import memory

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

Response format:
You MUST respond with ONLY valid JSON (no markdown, no code fences) in this exact structure:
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


def _get_mock_response(user_message: str, products: list) -> dict:
    """Generate a mock response based on user intent."""
    message_lower = user_message.lower()
    
    if any(word in message_lower for word in ["hello", "hi", "hey", "greetings"]):
        intent = "greeting"
    elif any(word in message_lower for word in ["dry", "oily", "skin"]):
        intent = "product_query"
    elif any(word in message_lower for word in ["acne", "pimple", "spots", "dark"]):
        intent = "skin_concern"
    elif any(word in message_lower for word in ["price", "budget", "cost"]):
        intent = "budget_query"
    elif any(word in message_lower for word in ["routine", "steps", "order"]):
        intent = "routine_request"
    elif any(word in message_lower for word in ["bye", "goodbye", "thanks"]):
        intent = "farewell"
    else:
        intent = "general_question"
    
    if intent == "greeting":
        message = "Hi there! 👋 Welcome to Gluzo Beauty! I'm your personal skincare advisor. Tell me about your skin type, concerns, or what you're looking for, and I'll help you find the perfect products!"
        follow_up = "What's your skin type or main concern?"
        recommended = []
    elif intent == "product_query" and products:
        message = f"Based on what you're looking for, I found {len(products)} great products! These are specifically formulated to address your needs."
        follow_up = "Would you like to know more about any of these?"
        recommended = products[:3]
    elif intent == "skin_concern" and products:
        message = f"I understand your concern! I've found {len(products)} targeted products that can help. These contain key ingredients proven to address this issue."
        follow_up = "Would any of these work for you?"
        recommended = products[:2]
    elif intent == "budget_query":
        message = "Great! What's your budget? We have options at all price points, from budget-friendly to premium. I can show you the best options within your range."
        follow_up = "What price range works best for you?"
        recommended = []
    elif intent == "routine_request" and products:
        message = "Perfect! Let me suggest a complete routine for you. Here's what I recommend:"
        follow_up = "Would you like to add any of these to your routine?"
        recommended = products[:4]
    elif intent == "farewell":
        message = "Thank you so much for visiting Gluzo! I hope you found what you were looking for. Come back anytime for skincare advice. Take care! 💕"
        follow_up = None
        recommended = []
    else:
        message = "That's a great question! Let me help you find the right products for your needs. Can you tell me more about your skin type or what specific concern you're trying to address?"
        follow_up = "What are you looking for today?"
        recommended = products[:2] if products else []
    
    return {
        "message": message,
        "recommended_products": recommended,
        "follow_up_question": follow_up,
        "intent": intent,
    }


def chat(session_id: str, user_message: str) -> dict:
    """Process a user message and return chatbot response (mock version)."""
    memory.add_message(session_id, "user", user_message)

    try:
        products = product_store.search(user_message, top_k=5)
        parsed = _get_mock_response(user_message, products)
        
        if parsed.get("recommended_products"):
            validated = []
            for prod in parsed["recommended_products"]:
                if isinstance(prod, dict) and "id" in prod:
                    validated.append({
                        "id": prod["id"],
                        "name": prod.get("name"),
                        "brand": prod.get("brand"),
                        "price": prod.get("price"),
                        "reason": prod.get("description", "Great choice for your skincare needs!")
                    })
            parsed["recommended_products"] = validated
        
        memory.add_message(session_id, "assistant", parsed.get("message", ""))

        return {
            "success": True,
            "data": parsed,
            "session_id": session_id,
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "session_id": session_id,
        }
