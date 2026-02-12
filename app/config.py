import os
from pathlib import Path
from dotenv import load_dotenv, find_dotenv

# Load environment (for TUZI_* overrides)
_ = load_dotenv(find_dotenv())
DATA_DIR = Path(os.getenv("DATA_DIR", "data"))
INDEX_DIR = Path(os.getenv("INDEX_DIR", "indices"))
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
# OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
TESSERACT_CMD = os.getenv("TESSERACT_CMD", "")

TUZI_API_KEY = os.getenv("TUZI_API_KEY")
TUZI_BASE_URL = os.getenv("TUZI_BASE_URL")

# Vision Model API Configuration
VISION_MODEL = os.getenv("VISION_MODEL")
VISION_URL = os.getenv("VISION_URL")

# Moonshot API Configuration
MOONSHOT_API_KEY = os.getenv("MOONSHOT_API_KEY")
MOONSHOT_BASE_URL = os.getenv("MOONSHOT_BASE_URL", "https://api.moonshot.cn/v1")
MOONSHOT_MODEL = os.getenv("MOONSHOT_MODEL", "kimi-k2.5")

DATA_DIR.mkdir(parents=True, exist_ok=True)
INDEX_DIR.mkdir(parents=True, exist_ok=True)
