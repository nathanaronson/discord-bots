# Discord Game Bots - Justfile
# Task automation for development and deployment

# Load .env file
set dotenv-load

# Default recipe - show available commands
default:
    @just --list

# Install dependencies
install:
    poetry install

# Install with dev dependencies
install-dev:
    poetry install --with dev

# Update dependencies
update:
    poetry update

# Run the bot
run:
    poetry run python src/main.py

# Run the bot with debug mode
debug:
    DEBUG_MODE=true poetry run python src/main.py

# Run tests
test:
    poetry run pytest

# Run tests with coverage
test-cov:
    poetry run pytest --cov=src --cov-report=term --cov-report=html

# Run tests with verbose output
test-verbose:
    poetry run pytest -vv

# Format code with black
format:
    poetry run black src tests

# Check code formatting
format-check:
    poetry run black --check src tests

# Lint code with ruff
lint:
    poetry run ruff check src tests

# Fix linting issues
lint-fix:
    poetry run ruff check --fix src tests

# Type check with mypy
typecheck:
    poetry run mypy src

# Run all quality checks
check: format-check lint typecheck

# Run all quality fixes
fix: format lint-fix

# Clean up generated files
clean:
    rm -rf __pycache__ .pytest_cache .coverage htmlcov .mypy_cache .ruff_cache
    find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
    find . -type f -name "*.pyc" -delete
    rm -f bot.log

# Install pre-commit hooks
pre-commit-install:
    poetry run pre-commit install

# Run pre-commit on all files
pre-commit:
    poetry run pre-commit run --all-files

# Build Docker image
docker-build:
    docker build -t discord-game-bots .

# Run with Docker
docker-run:
    docker run -d --env-file .env --name discord-bots discord-game-bots

# Stop Docker container
docker-stop:
    docker stop discord-bots && docker rm discord-bots

# View Docker logs
docker-logs:
    docker logs -f discord-bots

# Docker compose up
compose-up:
    docker-compose up -d

# Docker compose down
compose-down:
    docker-compose down

# Docker compose logs
compose-logs:
    docker-compose logs -f

# Create .env from example
env:
    cp .env.example .env
    @echo "Created .env file from .env.example"
    @echo "Please edit .env and add your Discord bot token"

# Show bot logs
logs:
    tail -f bot.log

# Interactive Python shell with bot context
shell:
    poetry run python -i -c "from src.main import *; import asyncio"

# Generate requirements.txt from Poetry
requirements:
    poetry export -f requirements.txt --output requirements.txt --without-hashes

# Show project info
info:
    @echo "Discord Game Bots v2.0.0"
    @echo "Python: $(poetry run python --version)"
    @echo "Poetry: $(poetry --version)"
    @echo "discord.py: $(poetry run python -c 'import discord; print(discord.__version__)')"

# Run a specific test file
test-file FILE:
    poetry run pytest tests/{{FILE}}

# Run bot with specific log level
run-log LEVEL:
    LOG_LEVEL={{LEVEL}} poetry run python src/main.py

# Watch for file changes and restart bot
watch:
    watchmedo auto-restart --pattern="*.py" --recursive --directory="src" poetry run python src/main.py

# Create a new game bot template
new-game NAME:
    mkdir -p src/bots/{{NAME}}
    touch src/bots/{{NAME}}/__init__.py
    echo "from discord.ext import commands\n\nclass {{NAME}}Cog(commands.Cog):\n    def __init__(self, bot):\n        self.bot = bot\n\nasync def setup(bot):\n    await bot.add_cog({{NAME}}Cog(bot))" > src/bots/{{NAME}}/cog.py
    echo "class {{NAME}}Game:\n    pass" > src/bots/{{NAME}}/game.py
    @echo "Created new game bot template: {{NAME}}"

# Backup game data
backup:
    mkdir -p backups
    tar -czf backups/backup-$(date +%Y%m%d-%H%M%S).tar.gz assets data *.json 2>/dev/null || true
    @echo "Backup created in backups/"

# Health check - verify bot can start
health:
    poetry run python -c "from src.main import DiscordGameBot; print('✓ Bot imports successfully')"
    poetry run python -c "from src.config import settings; print('✓ Settings loaded')"
    poetry run python -c "import discord; print(f'✓ discord.py v{discord.__version__} installed')"
    @echo "✓ Health check passed"