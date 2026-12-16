from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import URL

BASE_DIR = Path(__file__).resolve().parent.parent

class Settings(BaseSettings):

    # Application Configuration
    APP_NAME: str = "TravelMate AI"
    APP_VERSION: str = "1.0.0"

    # PostgreSQL Configuration
    DB_HOST: str
    DB_PORT: int
    DB_NAME: str
    DB_USER: str
    DB_PASSWORD: str

    # JWT Configuration
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # Redis Configuration
    REDIS_HOST: str
    REDIS_PORT: int
    REDIS_USERNAME: str = "default"
    REDIS_PASSWORD: str
    REDIS_SSL: bool = False
    REDIS_CACHE_TTL: int = 300
   
    # Chatbot Memory Configuration
    CHAT_HISTORY_TTL: int = 86400
    CHAT_MAX_MESSAGES: int = 20

    # AI Agent State Configuration

    AGENT_STATE_TTL: int = 86400

    # Gemini LLM Configuration
    GEMINI_API_KEY: str

    # Chatbot Memory Configuration
    CHAT_HISTORY_TTL: int = 86400
    CHAT_MAX_MESSAGES: int = 20

    # AI Agent State Configuration
    AGENT_STATE_TTL: int = 86400

     # Gemini LLM Configuration
    GEMINI_API_KEY: str
    GEMINI_MODEL: str
    GEMINI_FALLBACK_MODEL: str = "gemini-3.5-flash-lite"

    GEMINI_MAX_RETRIES: int = 2
    GEMINI_RETRY_DELAY: int = 2

    GEMINI_EMBEDDING_MODEL: str = "gemini-embedding-001"
    EMBEDDING_DIMENSIONS: int = 768

    FAISS_INDEX_NAME: str = "travelmate_index"
    RAG_TOP_K: int = 4
    #RAG_TOP_K represents the default number of relevant chunks retrieved for a user query.

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    @property
    def DATABASE_URL(self) -> URL:

        return URL.create(
            drivername="postgresql+psycopg2",
            username=self.DB_USER,
            password=self.DB_PASSWORD,
            host=self.DB_HOST,
            port=self.DB_PORT,
            database=self.DB_NAME

        )

settings = Settings()

