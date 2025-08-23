"""BlackJack game logic."""

import random
from dataclasses import dataclass, field
from enum import Enum


class Suit(Enum):
    """Card suits."""

    HEARTS = "♥️"
    DIAMONDS = "♦️"
    CLUBS = "♣️"
    SPADES = "♠️"


class Rank(Enum):
    """Card ranks with their values."""

    TWO = ("2", 2)
    THREE = ("3", 3)
    FOUR = ("4", 4)
    FIVE = ("5", 5)
    SIX = ("6", 6)
    SEVEN = ("7", 7)
    EIGHT = ("8", 8)
    NINE = ("9", 9)
    TEN = ("10", 10)
    JACK = ("J", 10)
    QUEEN = ("Q", 10)
    KING = ("K", 10)
    ACE = ("A", 11)  # Can also be 1

    @property
    def symbol(self) -> str:
        """Get the card symbol."""
        return self.value[0]

    @property
    def points(self) -> int:
        """Get the card value."""
        return self.value[1]


@dataclass
class Card:
    """Represents a playing card."""

    rank: Rank
    suit: Suit

    def __str__(self) -> str:
        """String representation of the card."""
        return f"{self.rank.symbol}{self.suit.value}"

    @property
    def value(self) -> int:
        """Get the card's value."""
        return self.rank.points


@dataclass
class Hand:
    """Represents a player's or dealer's hand."""

    cards: list[Card] = field(default_factory=list)

    def add_card(self, card: Card) -> None:
        """Add a card to the hand."""
        self.cards.append(card)

    def clear(self) -> None:
        """Clear all cards from the hand."""
        self.cards.clear()

    @property
    def value(self) -> int:
        """Calculate the hand's value, accounting for aces."""
        total = sum(card.value for card in self.cards)
        aces = sum(1 for card in self.cards if card.rank == Rank.ACE)

        # Adjust for aces (convert from 11 to 1 if needed)
        while total > 21 and aces > 0:
            total -= 10
            aces -= 1

        return total

    @property
    def is_blackjack(self) -> bool:
        """Check if the hand is a blackjack (21 with 2 cards)."""
        return len(self.cards) == 2 and self.value == 21

    @property
    def is_bust(self) -> bool:
        """Check if the hand is bust (over 21)."""
        return self.value > 21

    def __str__(self) -> str:
        """String representation of the hand."""
        return " ".join(str(card) for card in self.cards)


class Deck:
    """Represents a deck of cards."""

    SIZE: int = 52

    def __init__(self, num_decks: int = 1) -> None:
        """Initialize the deck.

        Args:
        ----
            num_decks: Number of standard decks to use

        """
        self.num_decks = num_decks
        self.cards: list[Card] = []
        self.reset()

    def reset(self) -> None:
        """Reset the deck with all cards."""
        self.cards = []
        for _ in range(self.num_decks):
            for suit in Suit:
                for rank in Rank:
                    self.cards.append(Card(rank, suit))
        self.shuffle()

    def shuffle(self) -> None:
        """Shuffle the deck."""
        random.shuffle(self.cards)

    def draw(self) -> Card:
        """Draw a card from the deck."""
        if not self.cards:
            self.reset()
        return self.cards.pop()

    @property
    def remaining(self) -> int:
        """Get the number of remaining cards."""
        return len(self.cards)


class PlayerAction(Enum):
    """Possible player actions."""

    HIT = "hit"
    STAND = "stand"
    DOUBLE_DOWN = "double"
    SPLIT = "split"


class GameResult(Enum):
    """Game result for a player."""

    WIN = "win"
    LOSE = "lose"
    PUSH = "push"  # Tie
    BLACKJACK = "blackjack"


@dataclass
class Player:
    """Represents a BlackJack player."""

    user_id: int
    name: str
    balance: int
    current_bet: int = 0
    hand: Hand = field(default_factory=Hand)
    is_standing: bool = False
    has_doubled_down: bool = False

    def place_bet(self, amount: int) -> bool:
        """Place a bet.

        Args:
        ----
            amount: Bet amount

        Returns:
        -------
            True if bet was placed successfully

        """
        if amount <= 0 or amount > self.balance:
            return False

        self.current_bet = amount
        return True

    def win(self, multiplier: float = 1.0) -> int:
        """Process a win.

        Args:
        ----
            multiplier: Win multiplier (1.5 for blackjack)

        Returns:
        -------
            Amount won

        """
        winnings = int(self.current_bet * multiplier)
        self.balance += winnings + self.current_bet
        return winnings

    def lose(self) -> int:
        """Process a loss.

        Returns
        -------
            Amount lost

        """
        loss = self.current_bet
        self.balance -= loss
        return loss

    def push(self) -> None:
        """Process a push (tie)."""
        # Bet is returned, no change to balance

    def reset_for_new_round(self) -> None:
        """Reset player state for a new round."""
        self.hand.clear()
        self.current_bet = 0
        self.is_standing = False
        self.has_doubled_down = False


@dataclass
class BlackJackGame:
    """Represents a BlackJack game session."""

    dealer_stand_value: int = 17
    num_decks: int = 6
    deck: Deck = field(init=False)
    dealer_hand: Hand = field(default_factory=Hand)
    players: dict[int, Player] = field(default_factory=dict)
    active_players: list[int] = field(default_factory=list)
    current_player_index: int = 0
    is_betting_phase: bool = True
    is_dealer_turn: bool = False

    def __post_init__(self) -> None:
        """Initialize the game."""
        self.deck = Deck(self.num_decks)

    def add_player(self, user_id: int, name: str, starting_balance: int) -> Player:
        """Add a player to the game.

        Args:
        ----
            user_id: Discord user ID
            name: Player name
            starting_balance: Starting balance

        Returns:
        -------
            The created player

        """
        if user_id in self.players:
            return self.players[user_id]

        player = Player(user_id, name, starting_balance)
        self.players[user_id] = player
        return player

    def remove_player(self, user_id: int) -> Player | None:
        """Remove a player from the game."""
        return self.players.pop(user_id, None)

    def start_round(self) -> bool:
        """Start a new round.

        Returns
        -------
            True if round started successfully

        """
        # Filter active players (those who placed bets)
        self.active_players = [
            uid for uid, player in self.players.items() if player.current_bet > 0
        ]

        if not self.active_players:
            return False

        # Reset states
        self.is_betting_phase = False
        self.is_dealer_turn = False
        self.current_player_index = 0
        self.dealer_hand.clear()

        # Deal initial cards
        for _ in range(2):
            for player_id in self.active_players:
                self.players[player_id].hand.add_card(self.deck.draw())
            self.dealer_hand.add_card(self.deck.draw())

        return True

    @property
    def current_player(self) -> Player | None:
        """Get the current active player."""
        if self.is_dealer_turn or self.current_player_index >= len(self.active_players):
            return None
        return self.players[self.active_players[self.current_player_index]]

    def player_hit(self, user_id: int) -> tuple[bool, str]:
        """Process a player hit action.

        Args:
        ----
            user_id: Player's user ID

        Returns:
        -------
            Tuple of (success, message)

        """
        player = self.players.get(user_id)
        if not player or player.is_standing:
            return False, "Cannot hit."

        player.hand.add_card(self.deck.draw())

        if player.hand.is_bust:
            player.is_standing = True
            return True, f"Bust! Hand value: {player.hand.value}"

        return True, f"Hit! Hand value: {player.hand.value}"

    def player_stand(self, user_id: int) -> tuple[bool, str]:
        """Process a player stand action.

        Args:
        ----
            user_id: Player's user ID

        Returns:
        -------
            Tuple of (success, message)

        """
        player = self.players.get(user_id)
        if not player:
            return False, "Player not found."

        player.is_standing = True
        return True, f"Standing with {player.hand.value}"

    def player_double_down(self, user_id: int) -> tuple[bool, str]:
        """Process a player double down action.

        Args:
        ----
            user_id: Player's user ID

        Returns:
        -------
            Tuple of (success, message)

        """
        player = self.players.get(user_id)
        if not player:
            return False, "Player not found."

        if len(player.hand.cards) != 2:
            return False, "Can only double down on initial hand."

        if player.balance < player.current_bet:
            return False, "Insufficient balance to double down."

        if player.has_doubled_down:
            return False, "Already doubled down."

        # Double the bet
        player.balance -= player.current_bet
        player.current_bet *= 2
        player.has_doubled_down = True

        # Draw one card and stand
        player.hand.add_card(self.deck.draw())
        player.is_standing = True

        if player.hand.is_bust:
            return True, f"Doubled down and bust! Hand value: {player.hand.value}"

        return True, f"Doubled down! Hand value: {player.hand.value}"

    def next_player(self) -> Player | None:
        """Move to the next player."""
        self.current_player_index += 1

        # Skip standing players
        while self.current_player_index < len(self.active_players):
            player = self.players[self.active_players[self.current_player_index]]
            if not player.is_standing:
                return player
            self.current_player_index += 1

        # All players done, dealer's turn
        if not self.is_dealer_turn:
            self.is_dealer_turn = True
            self.play_dealer_hand()

        return None

    def play_dealer_hand(self) -> None:
        """Play the dealer's hand according to standard rules."""
        while self.dealer_hand.value < self.dealer_stand_value:
            self.dealer_hand.add_card(self.deck.draw())

    def calculate_results(self) -> dict[int, tuple[GameResult, int]]:
        """Calculate game results for all players.

        Returns
        -------
            Dictionary mapping player ID to (result, amount won/lost)

        """
        results = {}
        dealer_value = self.dealer_hand.value
        dealer_bust = self.dealer_hand.is_bust

        for player_id in self.active_players:
            player = self.players[player_id]
            player_value = player.hand.value

            if player.hand.is_bust:
                # Player bust, loses
                amount = player.lose()
                results[player_id] = (GameResult.LOSE, -amount)
            elif dealer_bust:
                # Dealer bust, player wins
                if player.hand.is_blackjack:
                    amount = player.win(1.5)
                    results[player_id] = (GameResult.BLACKJACK, amount)
                else:
                    amount = player.win(1.0)
                    results[player_id] = (GameResult.WIN, amount)
            elif player.hand.is_blackjack and not self.dealer_hand.is_blackjack:
                # Player has blackjack, dealer doesn't
                amount = player.win(1.5)
                results[player_id] = (GameResult.BLACKJACK, amount)
            elif player_value > dealer_value:
                # Player wins
                amount = player.win(1.0)
                results[player_id] = (GameResult.WIN, amount)
            elif player_value == dealer_value:
                # Push (tie)
                player.push()
                results[player_id] = (GameResult.PUSH, 0)
            else:
                # Player loses
                amount = player.lose()
                results[player_id] = (GameResult.LOSE, -amount)

        return results

    def end_round(self) -> None:
        """End the current round and reset for next."""
        self.is_betting_phase = True
        self.is_dealer_turn = False
        self.current_player_index = 0

        for player in self.players.values():
            player.reset_for_new_round()

        self.dealer_hand.clear()

        # Shuffle deck if getting low
        if self.deck.remaining < Deck.SIZE:
            self.deck.reset()
