from os import environ
from dotenv import load_dotenv
from pathlib import Path

# Load .dev.env from project root
env_path = Path(__file__).parent.parent.parent.parent / ".dev.env"
load_dotenv(dotenv_path=env_path)

class Config:
    # DeepSeek API Configuration
    DEEPSEEK_API_KEY: str = environ.get("DEEPSEEK_API_KEY", "")
    DEEPSEEK_BASE_URL: str = environ.get("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
    DEEPSEEK_MODEL: str = environ.get("DEEPSEEK_MODEL", "deepseek-chat")

    DATA_PATH: str = "./customer_support_chat/data"
    LOG_LEVEL: str = environ.get("LOG_LEVEL", "DEBUG")
    SQLITE_DB_PATH: str = environ.get(
        "SQLITE_DB_PATH", "./customer_support_chat/data/health_supplement.db"
    )
    QDRANT_URL: str = environ.get("QDRANT_URL", "http://localhost:6333")
    RECREATE_COLLECTIONS: bool = environ.get("RECREATE_COLLECTIONS", "False")
    LIMIT_ROWS: int = environ.get("LIMIT_ROWS", "100")

def get_settings():
    return Config()