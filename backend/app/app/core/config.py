import os

class Settings:
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    MODEL: str = os.getenv("MODEL", "llama3.1")

settings = Settings()
