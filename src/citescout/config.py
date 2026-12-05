from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    llm_provider: str = "gemini"      # gemini,groq ,openai
    llm_model: str = "gemini-3.6-flash"
    temperature: float = 0.2

    google_api_key: str = ""
    groq_api_key: str = ""
    openai_api_key: str = ""
    tavily_api_key: str = ""

    max_sub_questions: int = 5
    max_search_loops: int = 2

    price_in_per_m: float = 0.75     # USD per 1M input tokens
    price_out_per_m: float = 3.75    # USD per 1M output tokens


settings = Settings()