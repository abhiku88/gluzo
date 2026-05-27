# Gluzo Beauty Shopping Chatbot Backend

AI-powered beauty shopping assistant that helps customers find skincare and beauty products through natural conversation. Built as a submission for the Gluzo Backend Developer Assignment.

**Live Demo**: http://localhost:8000 (after starting server)

## ✨ Features Implemented

### Core Requirements
- ✅ **Understand customer needs** - Extracts skin type, concerns, budget, preferences
- ✅ **Follow-up questions** - Asks clarifying questions for unclear queries
- ✅ **Product recommendations** - Grounded in actual product dataset
- ✅ **Explains recommendations** - "Why this product suits you" for each item
- ✅ **Natural conversation** - Human-like, non-robotic responses
- ✅ **No hallucination** - Only recommends products that exist (validated)

### Bonus Features
- ✅ **Conversation memory** - Per-session history stored in memory
- ✅ **Product ranking** - Relevance scoring with FAISS vector search
- ✅ **Vector search** - Semantic similarity using sentence-transformers + FAISS
- ✅ **Hinglish support** - Understands and responds in Hindi-English mix
- ✅ **Bundle recommendations** - Suggests multi-step skincare routines
- ✅ **Structured JSON output** - Consistent, parseable responses
- ✅ **Hallucination guardrails** - Post-LLM validation of product IDs

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Frontend (Browser)                       │
│         React-like HTML/CSS/JS Chat Interface              │
│         - Quick select buttons for skin types              │
│         - Message display with product cards               │
└────────────────┬────────────────────────────────────────────┘
                 │ HTTP/JSON
┌────────────────▼────────────────────────────────────────────┐
│                    FastAPI Backend                          │
├─────────────────────────────────────────────────────────────┤
│  POST /api/chat            → ChatBot Logic                  │
│  GET /api/products         → Product Catalog               │
│  GET /api/products/search  → Vector Search                 │
└────────────────┬───────────┬──────────────┬────────────────┘
                 │           │              │
        ┌────────▼─┐  ┌──────▼──┐   ┌──────▼─────┐
        │  FAISS   │  │ OpenAI  │   │  Session   │
        │ Vector   │  │ GPT 3.5 │   │  Memory    │
        │  Index   │  │  Turbo  │   │   (RAM)    │
        └──────────┘  └─────────┘   └────────────┘
              │
        ┌─────▼────────────┐
        │   products.csv   │
        │  25 beauty items │
        └──────────────────┘
```

## 🔧 Tech Stack

| Component | Technology |
|-----------|-----------|
| **Backend API** | Python 3.10 + FastAPI 0.104.1 |
| **LLM** | OpenAI GPT-3.5 Turbo (structured JSON) |
| **Vector Search** | FAISS + sentence-transformers (all-MiniLM-L6-v2) |
| **Server** | Uvicorn (ASGI) |
| **Frontend** | HTML5 + CSS3 + Vanilla JavaScript |
| **Data** | CSV (25 curated beauty products) |

## 📦 Project Structure

```
gluzo/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app & routes
│   ├── chatbot.py           # LLM chat logic
│   ├── product_store.py     # FAISS vector search
│   ├── conversation.py      # Session memory
│   ├── models.py            # Pydantic models
│   └── config.py            # Environment config
├── static/
│   └── index.html           # Frontend chat UI
├── products.csv             # Product dataset
├── requirements.txt         # Python dependencies
├── .env                     # Environment variables
├── .env.example             # Example env file
└── README.md
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip
- OpenAI API key

### Installation

```bash
# Clone repository
cd gluzo

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

### Running the Server

```bash
# Option 1: Development mode (with auto-reload)
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Option 2: Production mode
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Open browser: **http://localhost:8000**

## 📡 API Endpoints

### Chat Endpoint
**POST** `/api/chat`

Request:
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "I have oily skin with acne",
    "session_id": "optional-uuid"
  }'
```

Response:
```json
{
  "success": true,
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "data": {
    "message": "I understand! Oily, acne-prone skin needs products with ingredients like salicylic acid...",
    "recommended_products": [
      {
        "id": 3,
        "name": "Salicylic Acid Face Wash",
        "brand": "ClearSkin",
        "price": 449,
        "reason": "Contains 2% salicylic acid that effectively unclogs pores and reduces breakouts"
      },
      {
        "id": 9,
        "name": "Niacinamide Oil-Control Serum",
        "brand": "BalanceGlow",
        "price": 799,
        "reason": "Niacinamide regulates sebum production and minimizes pore appearance"
      }
    ],
    "follow_up_question": "What's your budget range for skincare products?",
    "intent": "skin_concern"
  }
}
```

### Products Endpoints

**GET** `/api/products` - List all products
```bash
curl http://localhost:8000/api/products
```

**GET** `/api/products/search?q=dry+skin&top_k=3` - Semantic search
```bash
curl "http://localhost:8000/api/products/search?q=dry+skin&top_k=3"
```

Response:
```json
{
  "query": "dry skin",
  "results": [
    {
      "id": 1,
      "name": "Vitamin C Brightening Serum",
      "brand": "Gluzo Glow",
      "relevance_score": 0.45,
      "price": 899
    }
  ]
}
```

## 💬 Example Conversation Flows

### Conversation 1: Acne-Prone Oily Skin
```
User: "I have oily skin with acne. What should I use?"

Bot: "I understand! Oily, acne-prone skin needs gentle but effective products. I'd recommend starting with a salicylic acid cleanser to unclog pores, followed by an oil-control serum. What's your budget range?"

User: "Around 500 rupees"

Bot: "Perfect! Here's what I recommend:
- Tea Tree Face Wash (₹379): Contains natural tea tree oil that fights acne-causing bacteria
- Neem Spot Treatment (₹299): Targeted solution for active breakouts"

User: "Can you suggest a complete routine?"

Bot: "Absolutely! Here's a complete skincare routine for oily, acne-prone skin:
1. Morning: Tea Tree Face Wash + Niacinamide Serum + Lightweight Gel Moisturizer + SPF Sunscreen
2. Evening: Tea Tree Face Wash + Spot Treatment + Gel Moisturizer
This routine will help control oil, prevent breakouts, and protect your skin."
```

### Conversation 2: Dry Skin (Hinglish)
```
User: "Meri skin bohot dry hai, kuch moisturizer suggest karo"

Bot: "Main samajhta hoon! Dry skin ko deep hydration aur nourishment chahiye. Mujhe aapka budget pata chale toh main perfect products suggest kar sakta hoon."

User: "Budget koi nahi, best recommendation de"

Bot: "Acha! Aapke liye ye products perfect hain:
- Hyaluronic Acid Moisturizer (₹599): Tatke retains moisture for 72 hours
- Vitamin E Night Cream (₹899): Deep nourishment raat bhar
- Rose Water Toner (₹249): Hydration ki base layer"
```

### Conversation 3: Anti-Aging Routine Request
```
User: "I'm looking for anti-aging products"

Bot: "Great! Anti-aging skincare focuses on reducing fine lines and boosting skin elasticity. To recommend the best products, I need to know:
1. What's your skin type? (dry, oily, combination)
2. Are you concerned about fine lines, dark spots, or loose skin?
3. What's your budget?"

User: "Normal skin, fine lines, 1000+ budget"

Bot: "Excellent! For anti-aging, I recommend:
- Retinol Night Cream (₹1299): Boosts collagen and reduces fine lines
- Vitamin C Brightening Serum (₹899): Brightens and tightens skin
- SPF 50 Sunscreen (₹699): Essential for preventing further aging"
```

### Conversation 4: Budget-Conscious Shopper
```
User: "I need a complete skincare routine but have only ₹1000 budget"

Bot: "I can definitely help! Here's a complete, affordable routine:
1. Face Wash (₹299) - Removes dirt and makeup
2. Toner (₹249) - Prepares skin for serums
3. Moisturizer (₹349) - Hydrates and protects
4. Sunscreen (₹249) - Daily UV protection

Total: ₹1146 (just slightly over, but covers all essentials!)"
```

## 🔬 Testing the Chatbot

### Via Browser
1. Open http://localhost:8000
2. Click quick-select buttons (Oily Skin, Dry Skin, etc.) or type custom messages
3. View product recommendations with explanations

### Via API (curl)

**Test 1: Product search**
```bash
curl "http://localhost:8000/api/products/search?q=oily+skin+acne"
```

**Test 2: Chat endpoint**
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "I have dry skin", "session_id": "test1"}'
```

**Test 3: Get all products**
```bash
curl http://localhost:8000/api/products | python -m json.tool | head -50
```

### Via Postman
Import the following requests:

**1. Get All Products**
- Method: GET
- URL: `http://localhost:8000/api/products`

**2. Search Products**
- Method: GET
- URL: `http://localhost:8000/api/products/search?q=acne&top_k=5`

**3. Chat Message**
- Method: POST
- URL: `http://localhost:8000/api/chat`
- Body (JSON):
  ```json
  {
    "message": "I have oily skin with acne",
    "session_id": "user123"
  }
  ```

## 🛡️ Safety & Guardrails

### Hallucination Prevention
Every recommended product ID is validated against the database before returning. If an LLM suggests a non-existent product, it's removed.

```python
# From chatbot.py
def _validate_products(recommended_ids):
    """Ensure all recommended products exist in database"""
    valid_products = []
    for pid in recommended_ids:
        if pid in product_store.product_ids:
            valid_products.append(pid)
    return valid_products
```

### Relevance Scoring
FAISS vector search ranks products by cosine similarity to user query.

```json
{
  "name": "Salicylic Acid Face Wash",
  "relevance_score": 0.4693  // Higher = More relevant
}
```

## 📊 Product Dataset

**25 curated products** across categories:
- **Cleansers**: Face wash, micellar water, gel cleanser
- **Serums**: Vitamin C, Niacinamide, Hyaluronic Acid
- **Moisturizers**: Gel, cream, oil
- **Treatments**: Retinol, spot treatment, masks
- **Sun Protection**: SPF 30, SPF 50
- **Body Care**: Lotion, scrub

Price range: ₹249 - ₹1999
Suitable for: All skin types (dry, oily, combination, sensitive)

## 🎯 Design Decisions Explained

### 1. Why RAG instead of fine-tuning?
- **Speed**: No training required
- **Flexibility**: Can update products.csv without retraining
- **Accuracy**: FAISS ensures product recommendations are real data
- **Cost-effective**: Uses pre-trained LLM + vector search

### 2. Why FAISS?
- Fast in-memory vector search
- Suitable for small-to-medium datasets (25 products)
- No external vector DB needed
- Persistent index on disk

### 3. Why Sentence Transformers?
- Lightweight embedding model (90MB)
- Fast inference (< 100ms per query)
- Excellent semantic understanding
- Pre-trained on product descriptions

### 4. Why Session Memory (RAM-based)?
- Simple, no database required
- Sufficient for prototype/demo
- Production: Consider Redis or PostgreSQL
- Each session isolated, multi-turn context preserved

### 5. Why Structured JSON?
- OpenAI `response_format={"type": "json_object"}` ensures valid JSON
- Parseable by frontend
- Easy to extract intent, products, follow-ups
- Prevents LLM from returning raw text

## 🚨 Limitations & Future Improvements

### Current Limitations
1. **OpenAI API Cost**: Requires active API credits
2. **No Persistent Storage**: Sessions lost on server restart
3. **Small Product Dataset**: 25 items (expandable)
4. **No User Analytics**: Can't track customer journey

### Future Enhancements
1. Add PostgreSQL for persistent conversation history
2. Implement user authentication & profiles
3. Add product inventory integration
4. Build admin dashboard for product management
5. Deploy to AWS/GCP with auto-scaling
6. Add multilingual support (Hindi, Tamil, Telugu, etc.)
7. Implement A/B testing for recommendations

## 📝 Requirements Checklist

- [x] **Understand customer needs** (skin type, concern, budget)
- [x] **Follow-up questions** (when query is unclear)
- [x] **Product recommendations** (from dataset)
- [x] **Explain recommendations** (why suitable)
- [x] **Natural tone** (conversational, not robotic)
- [x] **No hallucination** (validates product IDs)
- [x] **Conversation memory** (per session)
- [x] **Product ranking** (relevance score via FAISS)
- [x] **Vector search** (semantic similarity)
- [x] **Hinglish support** (Hindi-English understanding)
- [x] **Bundle recommendations** (skincare routines)
- [x] **Structured JSON** (consistent responses)
- [x] **Hallucination guardrails** (product validation)
- [x] **Frontend demo** (HTML chat UI)
- [x] **README with setup** (this file)
- [x] **Example conversations** (4+ flows documented)
- [x] **Clean code structure** (modular, commented)

## 📄 Files Included

- `app/main.py` - FastAPI application & routes
- `app/chatbot.py` - LLM logic & prompt engineering
- `app/product_store.py` - FAISS vector search
- `app/conversation.py` - Session memory management
- `app/models.py` - Pydantic request/response models
- `app/config.py` - Configuration & environment
- `static/index.html` - Frontend chat interface
- `products.csv` - Product dataset
- `requirements.txt` - Python dependencies
- `.env.example` - Environment template
- `README.md` - This file

## 🤝 Support & Contact

For questions about implementation:
1. Check API responses for error messages
2. Review logs from uvicorn server
3. Test endpoints individually with curl

## 📄 License

Built for Gluzo Backend Developer Assignment

Bot: Recommends Retinol Night Cream and Collagen Boosting Cream, explains retinol benefits
```

### 5. Greeting and follow-up
```
User: "Hi!"
Bot: Greets warmly, asks about skin type and concerns
User: "I have sensitive skin"
Bot: Asks about specific concerns, recommends Ceramide Repair Barrier Cream
```

## Project Structure
```
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI app and routes
│   ├── chatbot.py       # LLM integration and chat logic
│   ├── product_store.py # FAISS vector store and product search
│   ├── conversation.py  # Session memory management
│   ├── models.py        # Pydantic request/response models
│   └── config.py        # Configuration
├── static/
│   └── index.html       # Chat UI frontend
├── products.csv         # Product dataset
├── requirements.txt
├── .env.example
└── README.md
```
# gluzo
# gluzo
