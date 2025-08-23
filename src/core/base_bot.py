"""Base bot class for Discord Game Bots."""

from __future__ import annotations

from typing import Any

import discord
from discord.ext import commands

from src.config import settings
from src.utils import logger


class GameBot(commands.Bot):
    """Base class for game bots with common functionality."""

    def __init__(
        self,
        command_prefix: str | None = None,
        intents: discord.Intents | None = None,
        **kwargs: Any,
    ) -> None:
        """Initialize the game bot.

        Args:
        ----
            command_prefix: Command prefix (defaults to settings)
            intents: Discord intents (defaults to all)
            **kwargs: Additional arguments for commands.Bot

        """
        if intents is None:
            intents = discord.Intents.default()
            intents.message_content = True
            intents.members = True

        super().__init__(
            command_prefix=command_prefix or settings.command_prefix,
            intents=intents,
            **kwargs,
        )

        self.logger = logger

    async def setup_hook(self) -> None:
        """Set up the bot before it starts."""
        self.logger.info("Setting up bot...")
        await self.load_cogs()

    async def load_cogs(self) -> None:
        """Load all cogs/extensions."""
        # This will be overridden by subclasses

    async def on_ready(self) -> None:
        """Called when the bot is ready."""
        if self.user:
            self.logger.info(f"Bot {self.user} is ready!")
        self.logger.info(f"Connected to {len(self.guilds)} guilds")

        # Set presence
        await self.change_presence(
            activity=discord.Game(name=f"{settings.command_prefix}help for commands"),
        )

    async def on_command_error(
        self,
        ctx: commands.Context[Any],
        error: commands.CommandError,
    ) -> None:
        """Handle command errors."""
        if isinstance(error, commands.CommandNotFound):
            await ctx.send(
                f"❌ Command not found. Use `{settings.command_prefix}help` for available commands.",
            )
        elif isinstance(error, commands.MissingRequiredArgument):
            await ctx.send(f"❌ Missing required argument: {error.param.name}")
        elif isinstance(error, commands.BadArgument):
            await ctx.send(f"❌ Invalid argument: {error}")
        elif isinstance(error, commands.CheckFailure):
            await ctx.send("❌ You don't have permission to use this command.")
        elif isinstance(error, commands.CommandOnCooldown):
            await ctx.send(
                f"⏱️ Command on cooldown. Try again in {error.retry_after:.1f} seconds.",
            )
        else:
            self.logger.error(f"Unhandled error: {error}", exc_info=error)
            await ctx.send("❌ An unexpected error occurred. Please try again later.")

    async def on_guild_join(self, guild: discord.Guild) -> None:
        """Called when the bot joins a guild."""
        self.logger.info(f"Joined guild: {guild.name} (ID: {guild.id})")

    async def on_guild_remove(self, guild: discord.Guild) -> None:
        """Called when the bot leaves a guild."""
        self.logger.info(f"Left guild: {guild.name} (ID: {guild.id})")
