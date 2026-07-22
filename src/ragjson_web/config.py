"""Application configuration via pydantic-settings."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class AppConfig(BaseSettings):
    """Application configuration with env var support."""

    model_config = SettingsConfigDict(
        env_prefix="RAGJSON_",
        env_file=".env",
        env_file_encoding="utf-8",
    )

    # Server
    host: str = "127.0.0.1"
    port: int = 8000
    debug: bool = False

    # Knowledge base
    kb_root: str = "/root/ragjson-data/data/"

    # MCP subprocess pool
    mcp_command: str = "rag"
    mcp_args: list[str] = ["mcp"]
    mcp_timeout: int = 30
    mcp_pool_size: int = 3

    # Logging
    log_level: str = "INFO"
    log_file: str = "logs/ragjson-web.log"
    log_rotation: str = "10 MB"
    log_retention: str = "7 days"
