import os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
PRODUCT_CSV_PATH = os.getenv("PRODUCT_CSV_PATH", "products.csv")
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
LLM_MODEL = "gpt-3.5-turbo"
MAX_CONVERSATION_HISTORY = 20
TOP_K_PRODUCTS = 5
