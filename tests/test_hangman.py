"""Tests for Hangman game logic."""


from src.bots.hangman.game import GameState, HangmanGame


class TestHangmanGame:
    """Test cases for HangmanGame class."""

    def test_game_initialization(self) -> None:
        """Test game initializes correctly."""
        game = HangmanGame(word="python", max_lives=6)

        assert game.word == "python"
        assert game.lives == 6
        assert game.max_lives == 6
        assert game.state == GameState.IN_PROGRESS
        assert len(game.guessed_letters) == 0
        assert len(game.correct_letters) == 0

    def test_display_word_hidden(self) -> None:
        """Test word display with no guesses."""
        game = HangmanGame(word="python")
        assert game.display_word == "______"

    def test_display_word_partial(self) -> None:
        """Test word display with some correct guesses."""
        game = HangmanGame(word="python")
        game.correct_letters.update(["p", "t"])
        assert game.display_word == "p_t___"

    def test_guess_correct_letter(self) -> None:
        """Test guessing a correct letter."""
        game = HangmanGame(word="python")
        success, message = game.guess_letter("p")

        assert success is True
        assert "p" in game.guessed_letters
        assert "p" in game.correct_letters
        assert game.lives == 6

    def test_guess_incorrect_letter(self) -> None:
        """Test guessing an incorrect letter."""
        game = HangmanGame(word="python")
        success, message = game.guess_letter("x")

        assert success is False
        assert "x" in game.guessed_letters
        assert "x" not in game.correct_letters
        assert game.lives == 5

    def test_guess_already_guessed_letter(self) -> None:
        """Test guessing an already guessed letter."""
        game = HangmanGame(word="python")
        game.guess_letter("p")
        success, message = game.guess_letter("p")

        assert success is False
        assert "already guessed" in message.lower()
        assert game.lives == 6  # Lives shouldn't decrease

    def test_win_condition(self) -> None:
        """Test winning the game."""
        game = HangmanGame(word="cat")

        game.guess_letter("c")
        game.guess_letter("a")
        success, _ = game.guess_letter("t")

        assert success is True
        assert game.state == GameState.WON
        assert game.is_complete is True

    def test_lose_condition(self) -> None:
        """Test losing the game."""
        game = HangmanGame(word="python", max_lives=3)

        game.guess_letter("x")  # Wrong
        game.guess_letter("z")  # Wrong
        success, _ = game.guess_letter("q")  # Wrong

        assert success is False
        assert game.state == GameState.LOST
        assert game.is_complete is True
        assert game.lives == 0

    def test_guess_word_correct(self) -> None:
        """Test guessing the complete word correctly."""
        game = HangmanGame(word="python")
        success, message = game.guess_word("python")

        assert success is True
        assert game.state == GameState.WON
        assert game.display_word == "python"

    def test_guess_word_incorrect(self) -> None:
        """Test guessing the complete word incorrectly."""
        game = HangmanGame(word="python")
        success, message = game.guess_word("java")

        assert success is False
        assert game.lives == 5
        assert game.state == GameState.IN_PROGRESS

    def test_hangman_image_property(self) -> None:
        """Test hangman image filename generation."""
        game = HangmanGame(word="test", max_lives=6)

        assert game.hangman_image == "lives6.png"

        game.lives = 3
        assert game.hangman_image == "lives3.png"

        game.lives = 0
        assert game.hangman_image == "DEAD.png"
