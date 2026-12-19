from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import URL
from typing import Literal
from pydantic import Field, SecretStr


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
    
    DB_SSL_MODE: str = "prefer"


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

        # ==================================================
    # TRAVEL SEARCH SETTINGS
    # ==================================================

    HOTEL_SEARCH_MODE: Literal["demo", "live"] = "demo"

    FLIGHT_SEARCH_MODE: Literal["demo", "live"] = "demo"

    TRAIN_SEARCH_MODE: Literal["demo", "live"] = "demo"

    TRAVEL_SEARCH_CURRENCY: Literal["INR"] = "INR"

    TRAVEL_SEARCH_TIMEOUT: int = Field(
        default=30,
        ge=1,
        le=120
    )

    TRAVEL_SEARCH_CACHE_TTL: int = Field(
        default=300,
        ge=0,
        le=3600
    )

    # Hotel API

    HOTEL_API_PROVIDER: str = "none"

    HOTEL_API_BASE_URL: str = ""

    HOTEL_API_KEY: SecretStr = SecretStr("")

    # Flight API

    FLIGHT_API_PROVIDER: str = "none"

    FLIGHT_API_BASE_URL: str = ""

    FLIGHT_API_KEY: SecretStr = SecretStr("")

    FLIGHT_API_SECRET: SecretStr = SecretStr("")

    # Train API

    TRAIN_API_PROVIDER: str = "none"

    TRAIN_API_BASE_URL: str = ""

    TRAIN_API_KEY: SecretStr = SecretStr("")

        # ==================================================
    # TRAVEL SEARCH PROVIDER METHODS
    # ==================================================

    def get_travel_search_mode(
        self,
        search_type: str
    ) -> str:

        modes = {
            "hotel": self.HOTEL_SEARCH_MODE,
            "flight": self.FLIGHT_SEARCH_MODE,
            "train": self.TRAIN_SEARCH_MODE
        }

        search_type = search_type.strip().lower()

        if search_type not in modes:
            raise ValueError(
                f"Invalid search type: {search_type}"
            )

        return modes[search_type]


    def is_travel_provider_configured(
        self,
        search_type: str
    ) -> bool:

        search_type = search_type.strip().lower()

        providers = {
            "hotel": (
                self.HOTEL_API_PROVIDER,
                self.HOTEL_API_BASE_URL,
                self.HOTEL_API_KEY.get_secret_value()
            ),

            "flight": (
                self.FLIGHT_API_PROVIDER,
                self.FLIGHT_API_BASE_URL,
                self.FLIGHT_API_KEY.get_secret_value()
            ),

            "train": (
                self.TRAIN_API_PROVIDER,
                self.TRAIN_API_BASE_URL,
                self.TRAIN_API_KEY.get_secret_value()
            )
        }

        if search_type not in providers:
            raise ValueError(
                f"Invalid search type: {search_type}"
            )

        provider, base_url, api_key = providers[search_type]

        return (
            provider.strip().lower() not in ("", "none")
            and bool(base_url.strip())
            and bool(api_key.strip())
        )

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
        database=self.DB_NAME,
        query={
            "sslmode": self.DB_SSL_MODE
        }
    )
settings = Settings()

