# Discord Game Bots

A collection of fun and interactive Discord game bots including Hangman and BlackJack, built with discord.py.

## Features

### Hangman

- Classic word-guessing game with visual feedback
- Progressive difficulty with lives system
- Player statistics tracking
- Custom word list support

### BlackJack

- Full casino-style BlackJack implementation
- Multiple players support
- Betting system with persistent balances
- Standard BlackJack rules (hit, stand, double down)
- Dealer AI following casino rules

## Prerequisites

- Python 3.11 or higher
- Discord Bot Token ([Create one here](https://discord.com/developers/applications))
- Poetry for dependency management
- Just (command runner) for task automation

## Setup

Install dependencies:

```bash
just install
```

Set up environment variables:

```bash
just env
```

Edit `.env` and add your Discord bot token:

```env
DISCORD_TOKEN=your_discord_bot_token_here
```

## Configuration

The bot can be configured through environment variables in the `.env` file:

- `DISCORD_TOKEN`: Your Discord bot token (required)
- `COMMAND_PREFIX`: Bot command prefix (default: `!`)
- `DEBUG_MODE`: Enable debug logging (default: `false`)
- `LOG_LEVEL`: Logging level (default: `INFO`)
- `LOG_FILE`: Log file path (default: `bot.log`)
- `HANGMAN_MAX_LIVES`: Maximum lives in Hangman (default: `6`)
- `BLACKJACK_STARTING_MONEY`: Starting money for BlackJack (default: `1000`)
- `BLACKJACK_MIN_BET`: Minimum bet amount (default: `10`)

## Usage

### Running the Bot

```bash
just run
```

Run with debug mode:

```bash
just debug
```

Using Docker:

```bash
just docker-build
just docker-run
```

Using Docker Compose:

```bash
just compose-up
```

### Bot Commands

#### General

- `!help_games` - Show all available game commands

#### Hangman Commands

- `!hangman` or `!hm` - Start a new Hangman game
- `!hangman_stop` or `!hm_stop` - Stop the current game
- `!hangman_stats` or `!hm_stats` - Show your Hangman statistics

#### BlackJack Commands

- `!bj_join` or `!join` - Join the BlackJack table
- `!bj_leave` or `!leave` - Leave the BlackJack table
- `!bj_bet <amount>` or `!bet <amount>` - Place a bet
- `!bj_start` or `!start` or `!deal` - Start a new round
- `!hit` - Take another card
- `!stand` - Keep your current hand
- `!double` - Double down (double bet, one card)
- `!bj_balance` or `!balance` - Check your balance
- `!bj_players` or `!players` - Show all players at the table
- `!bj_rules` or `!rules` - Show BlackJack rules

## Development

### Running Tests

```bash
just test
```

With coverage:

```bash
just test-cov
```

Verbose output:

```bash
just test-verbose
```

### Code Quality

Run all quality checks:

```bash
just check
```

Format code:

```bash
just format
```

Lint code:

```bash
just lint
```

Type checking:

```bash
just typecheck
```

Fix all issues automatically:

```bash
just fix
```

### Pre-commit Hooks

Install pre-commit hooks:

```bash
just pre-commit-install
```

Run hooks manually:

```bash
just pre-commit
```

## Docker Support

Build the Docker image:

```bash
just docker-build
```

Run container:

```bash
just docker-run
```

Stop container:

```bash
just docker-stop
```

View logs:

```bash
just docker-logs
```

Run with Docker Compose:

```bash
just compose-up
```

Stop Docker Compose:

```bash
just compose-down
```

## Additional Commands

View all available commands:

```bash
just
```

Clean up generated files:

```bash
just clean
```

View bot logs:

```bash
just logs
```

Create a new game template:

```bash
just new-game <name>
```

Run health check:

```bash
just health
```

Show project info:

```bash
just info
```
