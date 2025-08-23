"""Configuration settings for Discord Game Bots."""

import os
from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # Discord Configuration
    discord_token: str = Field(..., description="Discord bot token")
    command_prefix: str = Field("!", description="Command prefix for bot commands")

    # Bot Settings
    debug_mode: bool = Field(False, description="Enable debug mode")

    # Logging Configuration
    log_level: str = Field("INFO", description="Logging level")
    log_file: str | None = Field(None, description="Log file path")

    # Game Settings
    hangman_max_lives: int = Field(6, description="Maximum lives in Hangman")
    hangman_word_file: Path = Field(
        Path("assets/hangman/words.txt"),
        description="Path to Hangman word list",
    )

    blackjack_starting_money: int = Field(1000, description="Starting money in BlackJack")
    blackjack_min_bet: int = Field(10, description="Minimum bet in BlackJack")
    blackjack_max_bet: int = Field(500, description="Maximum bet in BlackJack")
    blackjack_dealer_stand: int = Field(17, description="Dealer stands on this value")

    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        """Validate log level is valid."""
        valid_levels = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        v = v.upper()
        if v not in valid_levels:
            msg = f"Invalid log level: {v}. Must be one of {valid_levels}"
            raise ValueError(msg)
        return v

    @field_validator("command_prefix")
    @classmethod
    def validate_prefix(cls, v: str) -> str:
        """Validate command prefix."""
        if not v or len(v) > 3:
            msg = "Command prefix must be 1-3 characters"
            raise ValueError(msg)
        return v


# Global settings instance - provide all parameters to satisfy mypy
settings = Settings(
    discord_token=os.getenv("DISCORD_TOKEN", ""),
    command_prefix=os.getenv("COMMAND_PREFIX", "!"),
    debug_mode=os.getenv("DEBUG_MODE", "false").lower() == "true",
    log_level=os.getenv("LOG_LEVEL", "INFO"),
    log_file=os.getenv("LOG_FILE"),
    hangman_max_lives=int(os.getenv("HANGMAN_MAX_LIVES", "6")),
    hangman_word_file=Path(os.getenv("HANGMAN_WORD_FILE", "assets/hangman/words.txt")),
    blackjack_starting_money=int(os.getenv("BLACKJACK_STARTING_MONEY", "1000")),
    blackjack_min_bet=int(os.getenv("BLACKJACK_MIN_BET", "10")),
    blackjack_max_bet=int(os.getenv("BLACKJACK_MAX_BET", "500")),
    blackjack_dealer_stand=int(os.getenv("BLACKJACK_DEALER_STAND", "17")),
)
