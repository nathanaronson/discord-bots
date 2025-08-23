"""BlackJack game Discord cog."""

from __future__ import annotations

from typing import TYPE_CHECKING

import discord
from discord.ext import commands

from src.config import settings
from src.utils import logger

from .game import BlackJackGame, GameResult

if TYPE_CHECKING:
    from src.core import GameBot


class BlackJackCog(commands.Cog, name="BlackJack"):
    """BlackJack game commands and functionality."""

    def __init__(self, bot: commands.Bot) -> None:
        """Initialize the BlackJack cog.

        Args:
        ----
            bot: The Discord bot instance

        """
        self.bot = bot
        self.games: dict[int, BlackJackGame] = {}

    def get_or_create_game(self, channel_id: int) -> BlackJackGame:
        """Get or create a game for a channel."""
        if channel_id not in self.games:
            self.games[channel_id] = BlackJackGame(
                dealer_stand_value=settings.blackjack_dealer_stand,
            )
        return self.games[channel_id]

    def create_game_embed(
        self,
        game: BlackJackGame,
        title: str = "🃏 BlackJack",
        color: discord.Color = discord.Color.green(),
    ) -> discord.Embed:
        """Create an embed showing the game state."""
        embed = discord.Embed(title=title, color=color)

        # Show dealer's hand
        if game.is_betting_phase:
            dealer_display = "Waiting for bets..."
        elif game.is_dealer_turn or any(p.is_standing for p in game.players.values()):
            # Show full hand if dealer's turn or any player standing
            dealer_display = f"{game.dealer_hand} (Value: {game.dealer_hand.value})"
        # Show only first card during player turns
        elif game.dealer_hand.cards:
            dealer_display = f"{game.dealer_hand.cards[0]} ??"

        embed.add_field(name="🎰 Dealer", value=dealer_display, inline=False)

        # Show players' hands
        if game.active_players:
            for player_id in game.active_players:
                player = game.players[player_id]
                player_name = f"{'➡️ ' if game.current_player and game.current_player.user_id == player_id else ''}{player.name}"

                if player.hand.cards:
                    hand_display = f"{player.hand} (Value: {player.hand.value})"
                    if player.hand.is_bust:
                        hand_display += " 💥 BUST"
                    elif player.hand.is_blackjack:
                        hand_display += " 🎉 BLACKJACK"
                    elif player.is_standing:
                        hand_display += " ✋ STANDING"
                else:
                    hand_display = "No cards"

                hand_display += f"\nBet: ${player.current_bet} | Balance: ${player.balance}"

                embed.add_field(name=player_name, value=hand_display, inline=True)

        return embed

    @commands.command(name="bj_join", aliases=["join"])
    @commands.cooldown(1, 3, commands.BucketType.user)
    async def join_game(self, ctx: commands.Context[GameBot]) -> None:
        """Join the BlackJack game."""
        game = self.get_or_create_game(ctx.channel.id)

        if ctx.author.id in game.players:
            player = game.players[ctx.author.id]
            await ctx.send(
                f"✅ You're already in the game with ${player.balance} balance.",
            )
            return

        player = game.add_player(
            ctx.author.id,
            ctx.author.display_name,
            settings.blackjack_starting_money,
        )

        await ctx.send(
            f"✅ {ctx.author.mention} joined the game with ${player.balance}!",
        )
        logger.info(f"Player {ctx.author} joined BlackJack in channel {ctx.channel.id}")

    @commands.command(name="bj_leave", aliases=["leave"])
    async def leave_game(self, ctx: commands.Context[GameBot]) -> None:
        """Leave the BlackJack game."""
        game = self.get_or_create_game(ctx.channel.id)

        if ctx.author.id not in game.players:
            await ctx.send("❌ You're not in the game.")
            return

        player = game.remove_player(ctx.author.id)
        if player:
            await ctx.send(
                f"👋 {ctx.author.mention} left the game with ${player.balance}.",
            )
            logger.info(f"Player {ctx.author} left BlackJack in channel {ctx.channel.id}")

    @commands.command(name="bj_bet", aliases=["bet"])
    async def place_bet(self, ctx: commands.Context[GameBot], amount: int) -> None:
        """Place a bet for the next round."""
        game = self.get_or_create_game(ctx.channel.id)

        if ctx.author.id not in game.players:
            await ctx.send("❌ You need to join the game first! Use `!bj_join`")
            return

        if not game.is_betting_phase:
            await ctx.send("❌ Can't place bets during an active round.")
            return

        player = game.players[ctx.author.id]

        if amount < settings.blackjack_min_bet:
            await ctx.send(f"❌ Minimum bet is ${settings.blackjack_min_bet}.")
            return

        if amount > settings.blackjack_max_bet:
            await ctx.send(f"❌ Maximum bet is ${settings.blackjack_max_bet}.")
            return

        if player.place_bet(amount):
            await ctx.send(
                f"✅ {ctx.author.mention} placed a bet of ${amount}. "
                f"Balance: ${player.balance - amount}",
            )
        else:
            await ctx.send(
                f"❌ Invalid bet amount. Your balance is ${player.balance}.",
            )

    @commands.command(name="bj_start", aliases=["start", "deal"])
    @commands.cooldown(1, 5, commands.BucketType.channel)
    async def start_round(self, ctx: commands.Context[GameBot]) -> None:
        """Start a new round of BlackJack."""
        game = self.get_or_create_game(ctx.channel.id)

        if not game.is_betting_phase:
            await ctx.send("❌ A round is already in progress.")
            return

        if not game.start_round():
            await ctx.send("❌ No players have placed bets. Use `!bj_bet <amount>`")
            return

        # Check for immediate blackjacks
        for player_id in game.active_players:
            player = game.players[player_id]
            if player.hand.is_blackjack:
                player.is_standing = True

        embed = self.create_game_embed(game, "🎮 Round Started!")
        await ctx.send(embed=embed)

        # Start player turns
        if game.current_player:
            await ctx.send(
                f"🎯 {game.current_player.name}'s turn! Use `!hit`, `!stand`, or `!double`",
            )

        logger.info(f"BlackJack round started in channel {ctx.channel.id}")

    @commands.command(name="hit")
    async def hit(self, ctx: commands.Context[GameBot]) -> None:
        """Take another card."""
        game = self.get_or_create_game(ctx.channel.id)

        if game.is_betting_phase:
            await ctx.send("❌ No active round. Start one with `!bj_start`")
            return

        if not game.current_player or game.current_player.user_id != ctx.author.id:
            await ctx.send("❌ It's not your turn.")
            return

        success, message = game.player_hit(ctx.author.id)

        if success:
            player = game.players[ctx.author.id]

            embed = self.create_game_embed(game)
            embed.description = f"🎴 {message}"
            await ctx.send(embed=embed)

            if player.hand.is_bust or player.is_standing:
                # Move to next player
                next_player = game.next_player()
                if next_player:
                    await ctx.send(
                        f"🎯 {next_player.name}'s turn! Use `!hit`, `!stand`, or `!double`",
                    )
                elif game.is_dealer_turn:
                    await self.finish_round(ctx, game)
        else:
            await ctx.send(f"❌ {message}")

    @commands.command(name="stand")
    async def stand(self, ctx: commands.Context[GameBot]) -> None:
        """Keep your current hand."""
        game = self.get_or_create_game(ctx.channel.id)

        if game.is_betting_phase:
            await ctx.send("❌ No active round. Start one with `!bj_start`")
            return

        if not game.current_player or game.current_player.user_id != ctx.author.id:
            await ctx.send("❌ It's not your turn.")
            return

        success, message = game.player_stand(ctx.author.id)

        if success:
            embed = self.create_game_embed(game)
            embed.description = f"✋ {message}"
            await ctx.send(embed=embed)

            # Move to next player
            next_player = game.next_player()
            if next_player:
                await ctx.send(
                    f"🎯 {next_player.name}'s turn! Use `!hit`, `!stand`, or `!double`",
                )
            elif game.is_dealer_turn:
                await self.finish_round(ctx, game)
        else:
            await ctx.send(f"❌ {message}")

    @commands.command(name="double")
    async def double_down(self, ctx: commands.Context[GameBot]) -> None:
        """Double your bet and take one more card."""
        game = self.get_or_create_game(ctx.channel.id)

        if game.is_betting_phase:
            await ctx.send("❌ No active round. Start one with `!bj_start`")
            return

        if not game.current_player or game.current_player.user_id != ctx.author.id:
            await ctx.send("❌ It's not your turn.")
            return

        success, message = game.player_double_down(ctx.author.id)

        if success:
            embed = self.create_game_embed(game)
            embed.description = f"⏫ {message}"
            await ctx.send(embed=embed)

            # Move to next player
            next_player = game.next_player()
            if next_player:
                await ctx.send(
                    f"🎯 {next_player.name}'s turn! Use `!hit`, `!stand`, or `!double`",
                )
            elif game.is_dealer_turn:
                await self.finish_round(ctx, game)
        else:
            await ctx.send(f"❌ {message}")

    async def finish_round(self, ctx: commands.Context[GameBot], game: BlackJackGame) -> None:
        """Finish the round and show results."""
        results = game.calculate_results()

        # Create results embed
        embed = self.create_game_embed(game, "🏁 Round Complete!", discord.Color.gold())

        results_text = []
        for player_id, (result, amount) in results.items():
            player = game.players[player_id]

            if result == GameResult.BLACKJACK:
                emoji = "🎉"
                text = f"BLACKJACK! Won ${abs(amount)}"
            elif result == GameResult.WIN:
                emoji = "✅"
                text = f"Won ${abs(amount)}"
            elif result == GameResult.PUSH:
                emoji = "🤝"
                text = "Push (Tie)"
            else:
                emoji = "❌"
                text = f"Lost ${abs(amount)}"

            results_text.append(f"{emoji} **{player.name}**: {text} (Balance: ${player.balance})")

        embed.add_field(name="📊 Results", value="\n".join(results_text), inline=False)

        await ctx.send(embed=embed)

        # End round
        game.end_round()
        logger.info(f"BlackJack round ended in channel {ctx.channel.id}")

    @commands.command(name="bj_balance", aliases=["balance", "money"])
    async def check_balance(self, ctx: commands.Context[GameBot]) -> None:
        """Check your current balance."""
        game = self.get_or_create_game(ctx.channel.id)

        if ctx.author.id not in game.players:
            await ctx.send("❌ You're not in the game. Use `!bj_join`")
            return

        player = game.players[ctx.author.id]
        await ctx.send(f"💰 Your balance: ${player.balance}")

    @commands.command(name="bj_players", aliases=["players"])
    async def show_players(self, ctx: commands.Context[GameBot]) -> None:
        """Show all players in the game."""
        game = self.get_or_create_game(ctx.channel.id)

        if not game.players:
            await ctx.send("❌ No players in the game.")
            return

        embed = discord.Embed(
            title="👥 BlackJack Players",
            color=discord.Color.blue(),
        )

        for player in game.players.values():
            embed.add_field(
                name=player.name,
                value=f"Balance: ${player.balance}",
                inline=True,
            )

        await ctx.send(embed=embed)

    @commands.command(name="bj_rules", aliases=["rules"])
    async def show_rules(self, ctx: commands.Context[GameBot]) -> None:
        """Show BlackJack rules."""
        embed = discord.Embed(
            title="📖 BlackJack Rules",
            color=discord.Color.blue(),
        )

        rules = [
            "• The goal is to beat the dealer's hand without going over 21",
            "• Face cards are worth 10, Aces are worth 1 or 11",
            "• Each player starts with two cards",
            "• 'Hit' to take another card, 'Stand' to keep your hand",
            "• 'Double' to double your bet and take exactly one more card",
            "• If you go over 21, you bust and lose",
            "• Dealer must hit until reaching 17 or higher",
            "• BlackJack (21 with 2 cards) pays 1.5x your bet",
            f"• Minimum bet: ${settings.blackjack_min_bet}",
            f"• Maximum bet: ${settings.blackjack_max_bet}",
        ]

        embed.description = "\n".join(rules)
        embed.set_footer(text="Good luck! 🍀")

        await ctx.send(embed=embed)

    @commands.command(name="bj_reset")
    @commands.has_permissions(manage_messages=True)
    async def reset_game(self, ctx: commands.Context[GameBot]) -> None:
        """Reset the BlackJack game in this channel (admin only)."""
        if ctx.channel.id in self.games:
            del self.games[ctx.channel.id]
            await ctx.send("🔄 BlackJack game has been reset.")
            logger.info(f"BlackJack game reset in channel {ctx.channel.id}")
        else:
            await ctx.send("❌ No active game to reset.")


async def setup(bot: commands.Bot) -> None:
    """Set up the BlackJack cog."""
    await bot.add_cog(BlackJackCog(bot))
