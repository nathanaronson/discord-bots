"""Hangman game logic."""

import random
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path


class GameState(Enum):
    """Hangman game states."""

    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    WON = "won"
    LOST = "lost"


@dataclass
class HangmanGame:
    """Represents a single Hangman game instance."""

    word: str
    max_lives: int = 6
    lives: int = field(init=False)
    guessed_letters: set[str] = field(default_factory=set)
    correct_letters: set[str] = field(default_factory=set)
    state: GameState = field(default=GameState.IN_PROGRESS)

    def __post_init__(self) -> None:
        """Initialize game state."""
        self.lives = self.max_lives
        self.word = self.word.lower().strip()

    @property
    def display_word(self) -> str:
        """Get the word with hidden letters."""
        return "".join(letter if letter in self.correct_letters else "_" for letter in self.word)

    @property
    def is_complete(self) -> bool:
        """Check if the game is complete."""
        return self.state in (GameState.WON, GameState.LOST)

    @property
    def hangman_image(self) -> str:
        """Get the appropriate hangman image filename."""
        if self.lives == 0:
            return "DEAD.png"
        return f"lives{self.lives}.png"

    def guess_letter(self, letter: str) -> tuple[bool, str]:
        """Process a letter guess.

        Args:
        ----
            letter: The letter to guess

        Returns:
        -------
            Tuple of (success, message)

        """
        letter = letter.lower().strip()

        # Validate input
        if not letter or len(letter) != 1 or not letter.isalpha():
            return False, "Please guess a single letter."

        # Check if already guessed
        if letter in self.guessed_letters:
            return False, f"You already guessed '{letter}'."

        # Add to guessed letters
        self.guessed_letters.add(letter)

        # Check if correct
        if letter in self.word:
            self.correct_letters.add(letter)

            # Check for win
            if all(let in self.correct_letters for let in self.word):
                self.state = GameState.WON
                return True, f"Correct! The letter '{letter}' is in the word."

            return True, f"Correct! The letter '{letter}' is in the word."
        self.lives -= 1

        # Check for loss
        if self.lives == 0:
            self.state = GameState.LOST
            return False, f"Wrong! The letter '{letter}' is not in the word."

        return False, f"Wrong! The letter '{letter}' is not in the word."

    def guess_word(self, word: str) -> tuple[bool, str]:
        """Process a word guess.

        Args:
        ----
            word: The word to guess

        Returns:
        -------
            Tuple of (success, message)

        """
        word = word.lower().strip()

        if word == self.word:
            self.correct_letters.update(self.word)
            self.state = GameState.WON
            return True, "Correct! You guessed the word!"
        self.lives -= 1

        if self.lives == 0:
            self.state = GameState.LOST
            return False, "Wrong word! You lost all your lives."

        return False, f"Wrong word! You have {self.lives} lives left."


class HangmanWordProvider:
    """Provides random words for Hangman games."""

    def __init__(self, word_file: Path) -> None:
        """Initialize the word provider.

        Args:
        ----
            word_file: Path to the word list file

        """
        self.word_file = word_file
        self._words: list[str] = []
        self._load_words()

    def _load_words(self) -> None:
        """Load words from file."""
        if not self.word_file.exists():
            # Fallback words if file doesn't exist
            self._words = [
                "python",
                "discord",
                "hangman",
                "gaming",
                "computer",
                "programming",
                "developer",
                "software",
                "application",
                "database",
            ]
            return

        with open(self.word_file) as f:
            self._words = [
                word.strip().lower()
                for word in f.read().split()
                if word.strip() and len(word.strip()) == 5  # Only 5-letter words
            ]

        if not self._words:
            # Fallback if file is empty
            self._words = ["python", "discord", "hangman", "gaming", "computer"]

    def get_random_word(self) -> str:
        """Get a random word from the word list."""
        return random.choice(self._words)

    @property
    def word_count(self) -> int:
        """Get the number of available words."""
        return len(self._words)
