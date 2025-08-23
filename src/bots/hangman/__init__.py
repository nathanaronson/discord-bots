"""Hangman bot module."""

from .cog import HangmanCog
from .game import HangmanGame, HangmanWordProvider

__all__ = ["HangmanCog", "HangmanGame", "HangmanWordProvider"]
