"""Hangman game Discord cog."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

import discord
from discord.ext import commands

from src.config import settings
from src.utils import logger

from .game import GameState, HangmanGame, HangmanWordProvider

if TYPE_CHECKING:
    from src.core import GameBot


class HangmanCog(commands.Cog, name="Hangman"):
    """Hangman game commands and functionality."""

    def __init__(self, bot: commands.Bot) -> None:
        """Initialize the Hangman cog.

        Args:
        ----
            bot: The Discord bot instance

        """
        self.bot = bot
        self.word_provider = HangmanWordProvider(settings.hangman_word_file)
        self.active_games: dict[int, HangmanGame] = {}
        self.assets_path = Path("assets/hangman")

    def get_game(self, channel_id: int) -> HangmanGame | None:
        """Get the active game for a channel."""
        return self.active_games.get(channel_id)

    def create_game_embed(
        self, game: HangmanGame, author: discord.User | discord.Member
    ) -> discord.Embed:
        """Create an embed for the game state.

        Args:
        ----
            game: The Hangman game instance
            author: The player

        Returns:
        -------
            Discord embed with game information

        """
        # Determine embed color based on state
        if game.state == GameState.WON:
            color = discord.Color.green()
            title = "🎉 Hangman - You Won!"
        elif game.state == GameState.LOST:
            color = discord.Color.red()
            title = "💀 Hangman - Game Over"
        else:
            color = discord.Color.blue()
            title = "🎮 Hangman"

        embed = discord.Embed(title=title, color=color)
        embed.set_author(name=author.display_name, icon_url=author.display_avatar.url)

        # Add word display
        word_display = " ".join(game.display_word)
        embed.add_field(name="Word", value=f"```{word_display}```", inline=False)

        # Add game stats
        embed.add_field(name="Lives", value=f"❤️ {game.lives}/{game.max_lives}", inline=True)
        embed.add_field(
            name="Letters Guessed",
            value=", ".join(sorted(game.guessed_letters)) if game.guessed_letters else "None",
            inline=True,
        )

        # Add result message if game is complete
        if game.state == GameState.LOST:
            embed.add_field(
                name="The word was",
                value=f"**{game.word.upper()}**",
                inline=False,
            )

        # Set footer
        if game.is_complete:
            embed.set_footer(text="Type !hangman to play again!")
        else:
            embed.set_footer(text="Guess a letter or the whole word!")

        return embed

    @commands.command(name="hangman", aliases=["hm"])
    @commands.cooldown(1, 5, commands.BucketType.channel)
    async def start_hangman(self, ctx: commands.Context[GameBot]) -> None:
        """Start a new Hangman game."""
        channel_id = ctx.channel.id

        # Check if game already exists
        if channel_id in self.active_games:
            await ctx.send(
                "❌ A game is already in progress in this channel! "
                "Finish it or use `!hangman_stop` to end it.",
            )
            return

        # Create new game
        word = self.word_provider.get_random_word()
        game = HangmanGame(word=word, max_lives=settings.hangman_max_lives)
        self.active_games[channel_id] = game

        logger.info(f"Started Hangman game in channel {channel_id} with word: {word}")

        # Send initial embed
        embed = self.create_game_embed(game, ctx.author)

        # Add hangman image
        image_path = self.assets_path / game.hangman_image
        if image_path.exists():
            file = discord.File(image_path, filename=game.hangman_image)
            embed.set_image(url=f"attachment://{game.hangman_image}")
            await ctx.send(embed=embed, file=file)
        else:
            await ctx.send(embed=embed)

        # Wait for guesses
        await self.game_loop(ctx, game)

    async def game_loop(self, ctx: commands.Context[GameBot], game: HangmanGame) -> None:
        """Main game loop for processing guesses.

        Args:
        ----
            ctx: Command context
            game: The Hangman game instance

        """

        def check(message: discord.Message) -> bool:
            return (
                message.channel == ctx.channel
                and message.author == ctx.author
                and not message.content.startswith(settings.command_prefix)
            )

        while not game.is_complete:
            try:
                # Wait for user input
                message = await self.bot.wait_for("message", check=check, timeout=300.0)
                guess = message.content.strip()

                # Process guess
                if len(guess) == 1:
                    success, result_msg = game.guess_letter(guess)
                elif len(guess) == len(game.word):
                    success, result_msg = game.guess_word(guess)
                else:
                    await ctx.send(
                        f"❌ Please guess a single letter or the complete {len(game.word)}-letter word.",
                    )
                    continue

                # Send result
                embed = self.create_game_embed(game, ctx.author)
                embed.description = result_msg

                # Add hangman image
                image_path = self.assets_path / game.hangman_image
                if image_path.exists():
                    file = discord.File(image_path, filename=game.hangman_image)
                    embed.set_image(url=f"attachment://{game.hangman_image}")
                    await ctx.send(embed=embed, file=file)
                else:
                    await ctx.send(embed=embed)

            except TimeoutError:
                await ctx.send("⏱️ Game timed out due to inactivity.")
                break

        # Clean up
        del self.active_games[ctx.channel.id]
        logger.info(f"Hangman game ended in channel {ctx.channel.id}")

    @commands.command(name="hangman_stop", aliases=["hm_stop"])
    async def stop_hangman(self, ctx: commands.Context[GameBot]) -> None:
        """Stop the current Hangman game."""
        channel_id = ctx.channel.id

        if channel_id not in self.active_games:
            await ctx.send("❌ No active game in this channel.")
            return

        game = self.active_games[channel_id]
        del self.active_games[channel_id]

        await ctx.send(f"🛑 Game stopped. The word was: **{game.word.upper()}**")
        logger.info(f"Hangman game stopped in channel {channel_id}")

    @commands.command(name="hangman_stats", aliases=["hm_stats"])
    async def hangman_stats(self, ctx: commands.Context[GameBot]) -> None:
        """Show Hangman statistics."""
        embed = discord.Embed(
            title="📊 Hangman Statistics",
            color=discord.Color.blue(),
        )

        embed.add_field(
            name="Active Games",
            value=len(self.active_games),
            inline=True,
        )
        embed.add_field(
            name="Available Words",
            value=self.word_provider.word_count,
            inline=True,
        )
        embed.add_field(
            name="Max Lives",
            value=settings.hangman_max_lives,
            inline=True,
        )

        await ctx.send(embed=embed)


async def setup(bot: commands.Bot) -> None:
    """Set up the Hangman cog."""
    await bot.add_cog(HangmanCog(bot))
