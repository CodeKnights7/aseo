from pydantic import BaseSettings

class Settings(BaseSettings):
    OLLAMA_HOST: str = "http://ollama:11434"
    MODEL_REASONING: str = "deepseek-r1:7b"
    MODEL_ARCHITECTURE: str = "qwen2.5:7b"
    MODEL_CODE: str = "llama3.2:3b"
    MODEL_REVIEW: str = "mistral"
    DATABASE_URL: str = "sqlite:///./aseo.db"
    LOG_LEVEL: str = "INFO"
    PROJECT_NAME: str = "ASEO Pro Final"
    MAX_AGENT_ITERATIONS: int = 3
    SCORE_THRESHOLD: int = 70
    GITHUB_TOKEN: str | None = None
    DOCKER_HOST: str = "unix://var/run/docker.sock"

    class Config:
        env_file = ".env"

settings = Settings()
