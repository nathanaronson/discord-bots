"""Main entry point for Discord Game Bots."""

import asyncio
import sys
from pathlib import Path

import discord
from discord.ext import commands
from dotenv import load_dotenv

from src.config import settings
from src.core import GameBot
from src.utils import logger

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))


class DiscordGameBot(GameBot):
    """Main Discord bot with game functionality."""

    async def load_cogs(self) -> None:
        """Load all game cogs."""
        cogs = [
            "src.bots.hangman.cog",
            "src.bots.blackjack.cog",
        ]

        for cog in cogs:
            try:
                await self.load_extension(cog)
                logger.info(f"Loaded cog: {cog}")
            except Exception as e:
                logger.error(f"Failed to load cog {cog}: {e}")

    async def on_ready(self) -> None:
        """Called when the bot is ready."""
        await super().on_ready()

        # Log bot information
        if self.user:
            logger.info(f"Bot User: {self.user}")
            logger.info(f"Bot ID: {self.user.id}")
        logger.info(f"Discord.py Version: {discord.__version__}")
        logger.info(f"Python Version: {sys.version}")
        logger.info(f"Command Prefix: {settings.command_prefix}")

        # List available commands
        commands_list = [cmd.name for cmd in self.commands]
        logger.info(f"Available commands: {', '.join(commands_list)}")


async def main() -> None:
    """Main function to run the bot."""
    # Load environment variables
    load_dotenv()

    # Create bot instance
    bot = DiscordGameBot()

    # Add help command
    @bot.command(name="help_games")
    async def help_games(ctx: commands.Context[DiscordGameBot]) -> None:
        """Show help for game commands."""
        embed = discord.Embed(
            title="🎮 Discord Game Bots - Help",
            description="Available game commands",
            color=discord.Color.blue(),
        )

        # Hangman commands
        hangman_commands = [
            ("`!hangman` or `!hm`", "Start a new Hangman game"),
            ("`!hangman_stop` or `!hm_stop`", "Stop the current game"),
            ("`!hangman_stats` or `!hm_stats`", "Show Hangman statistics"),
        ]

        hangman_text = "\n".join([f"{cmd}: {desc}" for cmd, desc in hangman_commands])
        embed.add_field(name="🎯 Hangman", value=hangman_text, inline=False)

        # BlackJack commands
        blackjack_commands = [
            ("`!bj_join` or `!join`", "Join the BlackJack table"),
            ("`!bj_leave` or `!leave`", "Leave the BlackJack table"),
            ("`!bj_bet <amount>` or `!bet <amount>`", "Place a bet"),
            ("`!bj_start` or `!start` or `!deal`", "Start a new round"),
            ("`!hit`", "Take another card"),
            ("`!stand`", "Keep your current hand"),
            ("`!double`", "Double down (double bet, one card)"),
            ("`!bj_balance` or `!balance`", "Check your balance"),
            ("`!bj_players` or `!players`", "Show all players"),
            ("`!bj_rules` or `!rules`", "Show BlackJack rules"),
        ]

        blackjack_text = "\n".join([f"{cmd}: {desc}" for cmd, desc in blackjack_commands])
        embed.add_field(name="🃏 BlackJack", value=blackjack_text, inline=False)

        embed.set_footer(text=f"Prefix: {settings.command_prefix} | Have fun gaming!")

        await ctx.send(embed=embed)

    # Run the bot
    try:
        logger.info("Starting Discord Game Bot...")
        await bot.start(settings.discord_token)
    except KeyboardInterrupt:
        logger.info("Bot stopped by user.")
    except Exception as e:
        logger.error(f"Bot crashed: {e}", exc_info=True)
    finally:
        await bot.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot shutdown requested.")
    except Exception as e:
        logger.error(f"Failed to run bot: {e}", exc_info=True)
        sys.exit(1)
