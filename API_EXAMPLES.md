# API Examples - Gluzo Beauty Chatbot

Complete examples for testing all API endpoints with curl and Postman.

## Quick Reference

**Base URL:** `http://localhost:8000`

**Content-Type:** `application/json`

---

## 1. Get All Products

### cURL
```bash
curl http://localhost:8000/api/products
```

### Python (requests)
```python
import requests
response = requests.get("http://localhost:8000/api/products")
products = response.json()
print(f"Total products: {len(products['products'])}")
```

### Response (Abbreviated)
```json
{
  "products": [
    {
      "id": 1,
      "name": "Vitamin C Brightening Serum",
      "brand": "Gluzo Glow",
      "category": "Serums",
      "skin_type": "All",
      "concern": "Dullness|Pigmentation",
      "price": 899,
      "description": "Potent 15% Vitamin C serum...",
      "rating": 4.5
    },
    ...
  ]
}
```

---

## 2. Search Products by Query

### Basic Search
```bash
curl "http://localhost:8000/api/products/search?q=acne"
```

### Search with Custom Limit
```bash
curl "http://localhost:8000/api/products/search?q=oily+skin&top_k=10"
```

### Search Multiple Words
```bash
curl "http://localhost:8000/api/products/search?q=dry+skin+moisturizer&top_k=5"
```

### Python Example
```python
import requests

query = "acne prevention"
response = requests.get(
    "http://localhost:8000/api/products/search",
    params={"q": query, "top_k": 5}
)
results = response.json()
for product in results['results']:
    print(f"{product['name']} - Score: {product['relevance_score']:.3f}")
```

### Response
```json
{
  "query": "acne prevention",
  "results": [
    {
      "id": 3,
      "name": "Salicylic Acid Face Wash",
      "brand": "ClearSkin",
      "category": "Cleansers",
      "skin_type": "Oily|Acne-Prone",
      "concern": "Acne|Blackheads",
      "price": 449,
      "relevance_score": 0.4693
    },
    {
      "id": 16,
      "name": "Tea Tree Face Wash",
      "brand": "PureHerb",
      "relevance_score": 0.4224
    }
  ]
}
```

---

## 3. Send Chat Message

### Basic Chat
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "I have oily skin with acne",
    "session_id": "user123"
  }'
```

### Pretty-printed Response
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "I have oily skin with acne",
    "session_id": "user123"
  }' | python -m json.tool
```

### Python Example
```python
import requests
import json

response = requests.post(
    "http://localhost:8000/api/chat",
    json={
        "message": "I have oily skin with acne",
        "session_id": "user123"
    }
)

data = response.json()
if data['success']:
    print("Bot:", data['data']['message'])
    for product in data['data']['recommended_products']:
        print(f"  - {product['name']} (₹{product['price']})")
        print(f"    Reason: {product['reason']}")
else:
    print("Error:", data['error'])
```

### Response Format
```json
{
  "success": true,
  "session_id": "user123",
  "data": {
    "message": "I understand! Oily, acne-prone skin needs gentle but effective products. Let me recommend some products that will help control oil and prevent breakouts. What's your budget range?",
    "recommended_products": [
      {
        "id": 3,
        "name": "Salicylic Acid Face Wash",
        "brand": "ClearSkin",
        "price": 449,
        "reason": "2% Salicylic Acid deeply unclogs pores and reduces breakouts without over-drying"
      },
      {
        "id": 16,
        "name": "Tea Tree Face Wash",
        "brand": "PureHerb",
        "price": 379,
        "reason": "Natural tea tree oil fights acne-causing bacteria and leaves skin fresh"
      }
    ],
    "follow_up_question": "What's your budget range for skincare products?",
    "intent": "skin_concern"
  }
}
```

---

## 4. Multi-Turn Conversation (Conversation Memory)

### Message 1: Initial Query
```bash
SESSION_ID="conversation-demo-1"

curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d "{
    \"message\": \"I have combination skin with sensitivity\",
    \"session_id\": \"$SESSION_ID\"
  }" | python -m json.tool
```

### Message 2: Follow-up Question
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d "{
    \"message\": \"Can you suggest a complete routine?\",
    \"session_id\": \"$SESSION_ID\"
  }" | python -m json.tool
```

**Expected:** Bot remembers it's combination + sensitive skin, suggests appropriate routine.

### Message 3: Budget Question
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d "{
    \"message\": \"What if I have only ₹800 budget?\",
    \"session_id\": \"$SESSION_ID\"
  }" | python -m json.tool
```

**Expected:** Bot remembers skin type and adjusts recommendations to ₹800.

---

## 5. Test Scenarios with cURL

### Scenario 1: Budget-Conscious Shopper
```bash
SESSION_ID="budget-test"

# First message
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d "{
    \"message\": \"I need skincare products under ₹500\",
    \"session_id\": \"$SESSION_ID\"
  }"
```

### Scenario 2: Dry Skin Query
```bash
SESSION_ID="dry-skin-test"

curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d "{
    \"message\": \"My skin is very dry and flaky. What should I use?\",
    \"session_id\": \"$SESSION_ID\"
  }" | python -m json.tool
```

### Scenario 3: Hinglish Query
```bash
SESSION_ID="hinglish-test"

curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d "{
    \"message\": \"Meri skin bohot oily hai aur pimples aa rahe hain. Kuch acha suggest karo.\",
    \"session_id\": \"$SESSION_ID\"
  }" | python -m json.tool
```

### Scenario 4: Anti-Aging Routine
```bash
SESSION_ID="anti-aging-test"

curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d "{
    \"message\": \"Can you suggest an anti-aging skincare routine? I'm 35 with fine lines around eyes.\",
    \"session_id\": \"$SESSION_ID\"
  }" | python -m json.tool
```

### Scenario 5: Specific Ingredient
```bash
SESSION_ID="ingredient-test"

curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d "{
    \"message\": \"Do you have any products with retinol?\",
    \"session_id\": \"$SESSION_ID\"
  }" | python -m json.tool
```

---

## 6. Postman Collection (JSON Import)

Copy this JSON and import into Postman:

```json
{
  "info": {
    "name": "Gluzo Beauty Chatbot",
    "description": "Testing API endpoints",
    "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
  },
  "item": [
    {
      "name": "Products",
      "item": [
        {
          "name": "Get All Products",
          "request": {
            "method": "GET",
            "url": "http://localhost:8000/api/products"
          }
        },
        {
          "name": "Search Products - Acne",
          "request": {
            "method": "GET",
            "url": "http://localhost:8000/api/products/search?q=acne&top_k=5"
          }
        },
        {
          "name": "Search Products - Dry Skin",
          "request": {
            "method": "GET",
            "url": "http://localhost:8000/api/products/search?q=dry+skin+moisturizer&top_k=3"
          }
        }
      ]
    },
    {
      "name": "Chat",
      "item": [
        {
          "name": "Chat - Oily Skin",
          "request": {
            "method": "POST",
            "header": [
              {"key": "Content-Type", "value": "application/json"}
            ],
            "url": "http://localhost:8000/api/chat",
            "body": {
              "mode": "raw",
              "raw": "{\"message\": \"I have oily skin with acne\", \"session_id\": \"test-oily-1\"}"
            }
          }
        },
        {
          "name": "Chat - Dry Skin",
          "request": {
            "method": "POST",
            "header": [
              {"key": "Content-Type", "value": "application/json"}
            ],
            "url": "http://localhost:8000/api/chat",
            "body": {
              "mode": "raw",
              "raw": "{\"message\": \"My skin is very dry and sensitive\", \"session_id\": \"test-dry-1\"}"
            }
          }
        },
        {
          "name": "Chat - Routine Request",
          "request": {
            "method": "POST",
            "header": [
              {"key": "Content-Type", "value": "application/json"}
            ],
            "url": "http://localhost:8000/api/chat",
            "body": {
              "mode": "raw",
              "raw": "{\"message\": \"Can you suggest a complete skincare routine for oily skin?\", \"session_id\": \"test-routine-1\"}"
            }
          }
        },
        {
          "name": "Chat - Budget Query",
          "request": {
            "method": "POST",
            "header": [
              {"key": "Content-Type", "value": "application/json"}
            ],
            "url": "http://localhost:8000/api/chat",
            "body": {
              "mode": "raw",
              "raw": "{\"message\": \"I need skincare under ₹500\", \"session_id\": \"test-budget-1\"}"
            }
          }
        },
        {
          "name": "Chat - Hinglish",
          "request": {
            "method": "POST",
            "header": [
              {"key": "Content-Type", "value": "application/json"}
            ],
            "url": "http://localhost:8000/api/chat",
            "body": {
              "mode": "raw",
              "raw": "{\"message\": \"Meri skin bohot oily hai. Kuch accha suggest karo.\", \"session_id\": \"test-hinglish-1\"}"
            }
          }
        },
        {
          "name": "Chat - Multi-turn (Message 1)",
          "request": {
            "method": "POST",
            "header": [
              {"key": "Content-Type", "value": "application/json"}
            ],
            "url": "http://localhost:8000/api/chat",
            "body": {
              "mode": "raw",
              "raw": "{\"message\": \"I have combination skin\", \"session_id\": \"multi-turn-demo\"}"
            }
          }
        },
        {
          "name": "Chat - Multi-turn (Message 2)",
          "request": {
            "method": "POST",
            "header": [
              {"key": "Content-Type", "value": "application/json"}
            ],
            "url": "http://localhost:8000/api/chat",
            "body": {
              "mode": "raw",
              "raw": "{\"message\": \"Can you suggest a routine?\", \"session_id\": \"multi-turn-demo\"}"
            }
          }
        }
      ]
    }
  ]
}
```

**How to Import:**
1. Open Postman
2. Click "Import" (top-left)
3. Paste the JSON above
4. Click "Import"
5. Start testing!

---

## 7. Response Status Codes

| Code | Meaning | Example |
|------|---------|---------|
| 200 | Success | Chat request processed successfully |
| 400 | Bad Request | Empty message, invalid input |
| 422 | Validation Error | Missing required field |
| 500 | Server Error | OpenAI API down, internal error |

---

## 8. Error Examples

### Missing Required Field
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"session_id": "test"}'
```

**Response (422):**
```json
{
  "detail": [
    {
      "loc": ["body", "message"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

### OpenAI API Error (Insufficient Credits)
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "test", "session_id": "test"}'
```

**Response (200, but with error):**
```json
{
  "success": false,
  "data": null,
  "error": "Error code: 429 - You exceeded your current quota",
  "session_id": "test"
}
```

---

## 9. Performance Testing

### Measure Response Time
```bash
time curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "oily skin", "session_id": "perf-1"}'
```

**Expected:** ~2-5 seconds (including OpenAI API latency)

### Test Vector Search Speed
```bash
time curl "http://localhost:8000/api/products/search?q=acne"
```

**Expected:** <100ms (FAISS is very fast)

### Concurrent Requests
```bash
for i in {1..5}; do
  curl -X POST http://localhost:8000/api/chat \
    -H "Content-Type: application/json" \
    -d "{\"message\": \"test $i\", \"session_id\": \"concurrent-$i\"}" &
done
wait
```

---

## 10. Testing Checklist

- [ ] All products API returns 25 items
- [ ] Search returns products with relevance scores
- [ ] Chat returns valid JSON with recommended_products
- [ ] Follow-up questions are provided when needed
- [ ] Conversation memory works (multi-turn test)
- [ ] Budget constraints are respected
- [ ] Hinglish queries are understood
- [ ] No fabricated products recommended
- [ ] Response times are reasonable (<5s)
- [ ] Error messages are helpful
- [ ] Frontend loads at http://localhost:8000
- [ ] Button clicks send correct messages
- [ ] Product cards display with all info

---

## Quick Start Testing

```bash
# 1. Start server
uvicorn app.main:app --reload

# 2. List products
curl http://localhost:8000/api/products

# 3. Search
curl "http://localhost:8000/api/products/search?q=acne"

# 4. Chat
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "I have oily skin", "session_id": "test1"}'

# 5. Open browser
# Navigate to http://localhost:8000

# 6. Click "Oily Skin" button in UI
```

All tests should pass! ✅
