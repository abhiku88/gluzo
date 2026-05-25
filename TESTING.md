# Testing Guide - Gluzo Beauty Chatbot

Complete guide to test all features of the beauty shopping chatbot.

## Prerequisites

- Server running: `uvicorn app.main:app --reload`
- OpenAI API key configured in `.env`
- Browser access to http://localhost:8000

## 1. Browser UI Testing

### Access the Chat Interface
1. Open http://localhost:8000 in your browser
2. You should see the "Gluzo Beauty Assistant" header
3. Quick-select buttons appear: Oily Skin, Dry Skin, Acne-Prone, Anti-Aging, etc.

### Test Quick Select Buttons
Click on any button:
- **Oily Skin** → Bot recommends oil-control products
- **Dry Skin** → Bot recommends hydrating products
- **Acne-Prone** → Bot recommends acne-fighting products
- **Anti-Aging** → Bot recommends age-reversal products

### Test Custom Text Input
Type your own message:
- "I have combination skin with sensitivity"
- "Suggest a 3-step routine"
- "What products have retinol?"

## 2. API Testing with cURL

### Test 1: List All Products
```bash
curl http://localhost:8000/api/products | python -m json.tool
```

Expected: JSON array with 25 products, each having:
- `id`, `name`, `brand`, `category`, `price`, `description`, `rating`

### Test 2: Semantic Search
```bash
curl "http://localhost:8000/api/products/search?q=oily+skin+acne&top_k=3"
```

Expected: Top 3 products matching "oily skin acne" with relevance scores

### Test 3: Chat with Session ID
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "I have oily skin with acne",
    "session_id": "user-123"
  }' | python -m json.tool
```

Expected Response:
```json
{
  "success": true,
  "session_id": "user-123",
  "data": {
    "message": "I understand! Oily, acne-prone skin...",
    "recommended_products": [...],
    "follow_up_question": "What's your budget?",
    "intent": "skin_concern"
  }
}
```

### Test 4: Conversation Memory
Send two messages with same session_id:

**Message 1:**
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "I need skincare for oily skin",
    "session_id": "conversation-1"
  }' | python -m json.tool
```

**Message 2 (within same session):**
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Can you suggest a routine?",
    "session_id": "conversation-1"
  }' | python -m json.tool
```

Expected: Bot remembers it's oily skin and suggests routine accordingly

### Test 5: Budget-Conscious Query
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "I need skincare under ₹500",
    "session_id": "budget-test"
  }' | python -m json.tool
```

Expected: Only products under ₹500 recommended

### Test 6: Specific Ingredient Query
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Do you have retinol products?",
    "session_id": "ingredient-test"
  }' | python -m json.tool
```

Expected: Bot recommends Retinol Night Cream or similar

### Test 7: Hinglish Support
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Meri skin bohot dry hai, kuch achi cream suggest karo",
    "session_id": "hinglish-test"
  }' | python -m json.tool
```

Expected: Bot responds in Hinglish with moisturizer recommendations

## 3. Postman Collection

### Setup Postman Environment Variables
```json
{
  "base_url": "http://localhost:8000",
  "session_id": "postman-session-1"
}
```

### Request 1: Get All Products
- **Method**: GET
- **URL**: `{{base_url}}/api/products`
- **Response**: 200 OK with product array

### Request 2: Search Products
- **Method**: GET
- **URL**: `{{base_url}}/api/products/search?q=acne&top_k=5`
- **Response**: 200 OK with search results and relevance scores

### Request 3: Chat - Skin Concern
- **Method**: POST
- **URL**: `{{base_url}}/api/chat`
- **Body (JSON)**:
  ```json
  {
    "message": "I have oily skin with acne",
    "session_id": "{{session_id}}"
  }
  ```
- **Response**: 200 OK with recommendations

### Request 4: Chat - Follow-up
- **Method**: POST
- **URL**: `{{base_url}}/api/chat`
- **Body (JSON)**:
  ```json
  {
    "message": "Can you suggest a complete routine?",
    "session_id": "{{session_id}}"
  }
  ```
- **Response**: Bot remembers previous context, suggests routine

### Request 5: Chat - Budget Query
- **Method**: POST
- **URL**: `{{base_url}}/api/chat`
- **Body (JSON)**:
  ```json
  {
    "message": "I have ₹1000 budget",
    "session_id": "budget-{{session_id}}"
  }
  ```
- **Response**: Recommendations within budget

### Request 6: Chat - Routine Request
- **Method**: POST
- **URL**: `{{base_url}}/api/chat`
- **Body (JSON)**:
  ```json
  {
    "message": "Give me a complete skincare routine for dry skin",
    "session_id": "routine-{{session_id}}"
  }
  ```
- **Response**: 5-step routine with explanation

## 4. Example Test Scenarios

### Scenario 1: First-Time User (Oily Skin)
1. User visits http://localhost:8000
2. Clicks "Oily Skin" button
3. Bot recommends 2-3 oil-control products
4. User asks "Can I use these together?"
5. Bot suggests a routine combining them

### Scenario 2: Budget-Conscious Customer
1. User types "I have ₹700 budget"
2. Bot asks about skin type
3. User responds "Oily"
4. Bot recommends 3 products, total < ₹700
5. User asks "Any cheaper options?"
6. Bot refines recommendations

### Scenario 3: Multi-Step Routine Request
1. User types "Complete skincare routine for dry skin"
2. Bot suggests 4-5 products in order
3. User asks "How to use?"
4. Bot provides step-by-step instructions
5. User asks "Any alternatives?"
6. Bot suggests cheaper/premium alternatives

### Scenario 4: Hinglish Conversation
1. User: "Mera face bohot oily aur bhari pimples hain"
2. Bot responds in Hinglish with products
3. User: "Budget kya hai?"
4. Bot asks budget in Hinglish
5. Conversation continues naturally

## 5. Error Testing

### Test Invalid JSON
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d 'invalid json'
```

Expected: 422 Unprocessable Entity

### Test Missing Required Field
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"session_id": "test"}'
```

Expected: 422 Unprocessable Entity (missing "message" field)

### Test Empty Message
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "", "session_id": "test"}'
```

Expected: 400 Bad Request or 422 with validation error

## 6. Performance Testing

### Measure API Response Time
```bash
time curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "oily skin", "session_id": "perf-test"}'
```

Expected: Response within 2-5 seconds (depending on OpenAI API latency)

### Test Vector Search Speed
```bash
time curl "http://localhost:8000/api/products/search?q=acne"
```

Expected: Response within 100ms (FAISS is very fast)

### Test Multiple Concurrent Requests
```bash
for i in {1..5}; do
  curl -X POST http://localhost:8000/api/chat \
    -H "Content-Type: application/json" \
    -d "{\"message\": \"test $i\", \"session_id\": \"session-$i\"}" &
done
wait
```

Expected: All requests complete successfully

## 7. Quality Checks

### Check Response Format
Every `/api/chat` response should have:
- `success`: boolean
- `session_id`: string (UUID)
- `data` (if success=true):
  - `message`: string (conversational)
  - `recommended_products`: array of objects
  - `follow_up_question`: string or null
  - `intent`: string (from predefined list)

### Verify No Hallucination
Check that every `recommended_products[].id` exists in product database:
```bash
# Get all product IDs
curl http://localhost:8000/api/products | jq '.[].id'

# Run a chat query
curl -X POST http://localhost:8000/api/chat ... | jq '.data.recommended_products[].id'

# Verify each ID exists in the product list
```

### Check Product Cards Display
In browser, verify each product card shows:
- Product name
- Brand
- Price in rupees (₹)
- Reason why it's suitable

### Verify Conversation Memory
1. Send message 1 about "oily skin"
2. Send message 2 saying "Add anti-aging products"
3. Bot should recommend anti-aging products suitable for oily skin
4. This proves memory is working

## 8. Troubleshooting

### Issue: "Connection refused" on localhost:8000
**Solution**: Start the server with `uvicorn app.main:app --reload`

### Issue: OpenAI API error "insufficient_quota"
**Solution**: Add credits to OpenAI account at https://platform.openai.com/account/billing/

### Issue: Products not loading
**Solution**: Verify `products.csv` exists in project root with correct format

### Issue: Slow responses (>10 seconds)
**Solution**: Could be OpenAI API latency. Try test query again. Check OpenAI status at platform.openai.com

### Issue: Same response for different queries
**Solution**: May indicate LLM is being too restrictive. Check OpenAI API logs.

## 9. Success Criteria

All tests pass if:
- ✅ Server starts without errors
- ✅ Browser loads at http://localhost:8000
- ✅ Quick-select buttons work
- ✅ Text chat works
- ✅ All products list loads
- ✅ Search returns relevant products
- ✅ Chat returns valid JSON responses
- ✅ Conversation memory works (2+ turn dialogues)
- ✅ Follow-up questions are contextual
- ✅ Budget constraints are respected
- ✅ No fabricated products recommended
- ✅ Hinglish queries understood
- ✅ Response times < 5 seconds
- ✅ No console errors in browser

## 10. Screenshots to Include

1. **Browser UI** - Home page with quick-select buttons
2. **Button Click** - After clicking "Oily Skin"
3. **Product Recommendations** - Cards with name, brand, price, reason
4. **Text Chat** - Custom message and bot response
5. **Multi-turn Conversation** - User asking follow-up question
6. **API Response** - Formatted JSON from /api/chat
7. **Search Results** - Products sorted by relevance score
8. **Error Handling** - Invalid input error message
