"""Tests for BlackJack game logic."""


from src.bots.blackjack.game import Card, Deck, Hand, Rank, Suit


class TestCard:
    """Test cases for Card class."""

    def test_card_creation(self) -> None:
        """Test card creation and properties."""
        card = Card(Rank.ACE, Suit.HEARTS)

        assert card.rank == Rank.ACE
        assert card.suit == Suit.HEARTS
        assert card.value == 11
        assert str(card) == "A♥️"

    def test_face_card_values(self) -> None:
        """Test face card values are 10."""
        king = Card(Rank.KING, Suit.SPADES)
        queen = Card(Rank.QUEEN, Suit.DIAMONDS)
        jack = Card(Rank.JACK, Suit.CLUBS)

        assert king.value == 10
        assert queen.value == 10
        assert jack.value == 10


class TestHand:
    """Test cases for Hand class."""

    def test_empty_hand(self) -> None:
        """Test empty hand initialization."""
        hand = Hand()

        assert len(hand.cards) == 0
        assert hand.value == 0
        assert hand.is_blackjack is False
        assert hand.is_bust is False

    def test_add_cards(self) -> None:
        """Test adding cards to hand."""
        hand = Hand()
        card1 = Card(Rank.TWO, Suit.HEARTS)
        card2 = Card(Rank.THREE, Suit.CLUBS)

        hand.add_card(card1)
        hand.add_card(card2)

        assert len(hand.cards) == 2
        assert hand.value == 5

    def test_blackjack_detection(self) -> None:
        """Test blackjack detection (21 with 2 cards)."""
        hand = Hand()
        hand.add_card(Card(Rank.ACE, Suit.HEARTS))
        hand.add_card(Card(Rank.KING, Suit.SPADES))

        assert hand.value == 21
        assert hand.is_blackjack is True
        assert hand.is_bust is False

    def test_bust_detection(self) -> None:
        """Test bust detection (over 21)."""
        hand = Hand()
        hand.add_card(Card(Rank.KING, Suit.HEARTS))
        hand.add_card(Card(Rank.QUEEN, Suit.SPADES))
        hand.add_card(Card(Rank.JACK, Suit.DIAMONDS))

        assert hand.value == 30
        assert hand.is_bust is True
        assert hand.is_blackjack is False

    def test_ace_value_adjustment(self) -> None:
        """Test ace value adjusts from 11 to 1 when needed."""
        hand = Hand()

        # Ace + 5 = 16 (Ace counts as 11)
        hand.add_card(Card(Rank.ACE, Suit.HEARTS))
        hand.add_card(Card(Rank.FIVE, Suit.CLUBS))
        assert hand.value == 16

        # Ace + 5 + King = 16 (Ace counts as 1)
        hand.add_card(Card(Rank.KING, Suit.SPADES))
        assert hand.value == 16
        assert hand.is_bust is False

    def test_multiple_aces(self) -> None:
        """Test multiple aces in hand."""
        hand = Hand()

        # Two aces = 12 (one counts as 11, one as 1)
        hand.add_card(Card(Rank.ACE, Suit.HEARTS))
        hand.add_card(Card(Rank.ACE, Suit.SPADES))
        assert hand.value == 12

        # Two aces + 9 = 21 (both aces count as 1)
        hand.add_card(Card(Rank.NINE, Suit.DIAMONDS))
        assert hand.value == 21

    def test_clear_hand(self) -> None:
        """Test clearing a hand."""
        hand = Hand()
        hand.add_card(Card(Rank.KING, Suit.HEARTS))
        hand.add_card(Card(Rank.QUEEN, Suit.SPADES))

        assert len(hand.cards) == 2
        assert hand.value == 20

        hand.clear()

        assert len(hand.cards) == 0
        assert hand.value == 0


class TestDeck:
    """Test cases for Deck class."""

    def test_deck_initialization(self) -> None:
        """Test deck initializes with correct number of cards."""
        deck = Deck(num_decks=1)
        assert deck.remaining == Deck.SIZE

        deck = Deck(num_decks=2)
        assert deck.remaining == Deck.SIZE * 2

    def test_draw_card(self) -> None:
        """Test drawing cards from deck."""
        deck = Deck(num_decks=1)
        initial_count = deck.remaining

        card = deck.draw()

        assert isinstance(card, Card)
        assert deck.remaining == initial_count - 1

    def test_deck_reset(self) -> None:
        """Test deck resets when empty."""
        deck = Deck(num_decks=1)

        # Draw all cards
        cards_drawn = []
        while deck.remaining > 0:
            cards_drawn.append(deck.draw())

        assert len(cards_drawn) == Deck.SIZE
        assert deck.remaining == 0

        # Drawing from empty deck should trigger reset
        new_card = deck.draw()
        assert isinstance(new_card, Card)
        assert deck.remaining == 51  # Reset minus one drawn
