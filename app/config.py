import os
from dotenv import load_dotenv

load_dotenv()

PRODUCT_CSV_PATH = os.getenv("PRODUCT_CSV_PATH", "products.csv")
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

MAX_CONVERSATION_HISTORY = 20
TOP_K_PRODUCTS = 5
