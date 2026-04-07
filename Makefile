# =============================================================================
# Bitbucket MCP Server — Makefile
# Project manager: uv (with pip fallback)
# =============================================================================

PYTHON        := python3
UV            := uv
VENV_DIR      := .venv
VENV_PYTHON   := $(VENV_DIR)/bin/python
VENV_PIP      := $(VENV_DIR)/bin/pip
SERVER        := server.py
ENV_FILE      := .env
ENV_EXAMPLE   := .env.example

# Detect OS for open command
UNAME := $(shell uname -s)
ifeq ($(UNAME), Darwin)
	OPEN := open
else ifeq ($(UNAME), Linux)
	OPEN := xdg-open
else
	OPEN := start
endif

# Detect if uv is available, fallback to pip
HAS_UV := $(shell command -v $(UV) 2>/dev/null)

.DEFAULT_GOAL := help

# =============================================================================
# HELP
# =============================================================================

.PHONY: help
help: ## Show this help message
	@echo ""
	@echo "  ╔══════════════════════════════════════════════════╗"
	@echo "  ║       Bitbucket MCP Server — Make Commands       ║"
	@echo "  ╚══════════════════════════════════════════════════╝"
	@echo ""
	@echo "  Usage: make <target>"
	@echo ""
	@echo "  ── Setup ─────────────────────────────────────────"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; /^(env|install|install-dev|sync|update)/ {printf "  \033[36m%-22s\033[0m %s\n", $$1, $$2}'
	@echo ""
	@echo "  ── Run ───────────────────────────────────────────"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; /^(run|dev)/ {printf "  \033[36m%-22s\033[0m %s\n", $$1, $$2}'
	@echo ""
	@echo "  ── Quality ───────────────────────────────────────"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; /^(lint|format|typecheck|check)/ {printf "  \033[36m%-22s\033[0m %s\n", $$1, $$2}'
	@echo ""
	@echo "  ── Test ──────────────────────────────────────────"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; /^test/ {printf "  \033[36m%-22s\033[0m %s\n", $$1, $$2}'
	@echo ""
	@echo "  ── Maintenance ───────────────────────────────────"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; /^(clean|reset|info|lock|export)/ {printf "  \033[36m%-22s\033[0m %s\n", $$1, $$2}'
	@echo ""
	@echo "  ── Claude Code (Terminal) ────────────────────────"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; /^(config|claude)/ {printf "  \033[36m%-22s\033[0m %s\n", $$1, $$2}'
	@echo ""

# =============================================================================
# ENVIRONMENT SETUP
# =============================================================================

.PHONY: env
env: ## Create .env file from .env.example (skips if already exists)
	@if [ -f "$(ENV_FILE)" ]; then \
		echo "  ⚠️  $(ENV_FILE) already exists — skipping."; \
		echo "     Edit it manually: nano $(ENV_FILE)"; \
	else \
		cp $(ENV_EXAMPLE) $(ENV_FILE); \
		echo "  ✅ Created $(ENV_FILE) from $(ENV_EXAMPLE)"; \
		echo "  👉 Open it and fill in your credentials:"; \
		echo "     BITBUCKET_USERNAME=your_username"; \
		echo "     BITBUCKET_APP_PASSWORD=your_app_password"; \
	fi

.PHONY: env-force
env-force: ## Overwrite .env with a fresh copy from .env.example
	@cp $(ENV_EXAMPLE) $(ENV_FILE)
	@echo "  ✅ $(ENV_FILE) reset from $(ENV_EXAMPLE)"

.PHONY: env-show
env-show: ## Show current .env values (masks password)
	@if [ ! -f "$(ENV_FILE)" ]; then \
		echo "  ❌ No $(ENV_FILE) found. Run: make env"; \
		exit 1; \
	fi
	@echo "  📋 Current .env:"
	@awk -F= '/^#/{print "  " $$0; next} /APP_PASSWORD/{print "  " $$1 "=*****(hidden)"; next} NF{print "  " $$0}' $(ENV_FILE)

# =============================================================================
# VIRTUAL ENVIRONMENT
# =============================================================================

$(VENV_DIR): ## Internal: create venv using uv or python
ifdef HAS_UV
	@echo "  🚀 Creating venv with uv..."
	@$(UV) venv $(VENV_DIR) --python $(PYTHON)
else
	@echo "  🐍 uv not found — creating venv with python..."
	@$(PYTHON) -m venv $(VENV_DIR)
endif
	@echo "  ✅ Virtual environment created at $(VENV_DIR)/"

# =============================================================================
# INSTALL
# =============================================================================

.PHONY: install
install: $(VENV_DIR) env ## Create venv + install production deps (uv preferred, pip fallback)
ifdef HAS_UV
	@echo "  📦 Installing with uv..."
	@$(UV) pip install --python $(VENV_PYTHON) -r requirements.txt
else
	@echo "  📦 Installing with pip..."
	@$(VENV_PIP) install --upgrade pip
	@$(VENV_PIP) install -r requirements.txt
endif
	@echo ""
	@echo "  ✅ Installation complete!"
	@echo "  👉 Next: fill in your credentials → make env-show"
	@echo "  👉 Then run the server      → make run"

.PHONY: install-dev
install-dev: $(VENV_DIR) env ## Create venv + install production + dev deps
ifdef HAS_UV
	@echo "  📦 Installing all deps (prod + dev) with uv..."
	@$(UV) pip install --python $(VENV_PYTHON) -r requirements.txt
	@$(UV) pip install --python $(VENV_PYTHON) pytest pytest-asyncio ruff mypy
else
	@echo "  📦 Installing all deps (prod + dev) with pip..."
	@$(VENV_PIP) install --upgrade pip
	@$(VENV_PIP) install -r requirements.txt
	@$(VENV_PIP) install pytest pytest-asyncio ruff mypy
endif
	@echo "  ✅ Dev installation complete!"

.PHONY: sync
sync: ## Sync deps from pyproject.toml using uv (or pip from requirements.txt)
ifdef HAS_UV
	@echo "  🔄 Syncing with uv sync..."
	@$(UV) sync
else
	@echo "  🔄 Syncing with pip..."
	@$(VENV_PIP) install --upgrade pip
	@$(VENV_PIP) install -r requirements.txt
endif
	@echo "  ✅ Sync complete!"

.PHONY: update
update: ## Update all dependencies to latest compatible versions
ifdef HAS_UV
	@echo "  ⬆️  Updating deps with uv..."
	@$(UV) lock --upgrade
	@$(UV) sync
else
	@echo "  ⬆️  Updating deps with pip..."
	@$(VENV_PIP) install --upgrade -r requirements.txt
endif
	@echo "  ✅ Dependencies updated!"

# =============================================================================
# RUN
# =============================================================================

.PHONY: run
run: ## Run the MCP server (loads .env automatically)
	@if [ ! -f "$(ENV_FILE)" ]; then \
		echo "  ❌ Missing $(ENV_FILE). Run: make env"; \
		exit 1; \
	fi
	@if [ ! -f "$(VENV_PYTHON)" ]; then \
		echo "  ❌ No venv found. Run: make install"; \
		exit 1; \
	fi
	@echo "  🚀 Starting Bitbucket MCP Server..."
	@export $$(grep -v '^#' $(ENV_FILE) | xargs) && $(VENV_PYTHON) $(SERVER)

.PHONY: dev
dev: ## Run server with auto-reload on file changes (requires watchdog)
	@if [ ! -f "$(ENV_FILE)" ]; then \
		echo "  ❌ Missing $(ENV_FILE). Run: make env"; \
		exit 1; \
	fi
	@echo "  🔁 Starting in dev mode (watching for changes)..."
	@$(VENV_PIP) show watchdog > /dev/null 2>&1 || $(VENV_PIP) install watchdog
	@export $$(grep -v '^#' $(ENV_FILE) | xargs) && \
		$(VENV_PYTHON) -m watchmedo auto-restart \
			--patterns="*.py" \
			--recursive \
			-- $(VENV_PYTHON) $(SERVER)

# =============================================================================
# CODE QUALITY
# =============================================================================

.PHONY: lint
lint: ## Run ruff linter
	@echo "  🔍 Linting with ruff..."
ifdef HAS_UV
	@$(UV) run ruff check $(SERVER) || $(VENV_PYTHON) -m ruff check $(SERVER)
else
	@$(VENV_PYTHON) -m ruff check $(SERVER)
endif

.PHONY: format
format: ## Auto-format code with ruff
	@echo "  🎨 Formatting with ruff..."
ifdef HAS_UV
	@$(UV) run ruff format $(SERVER) || $(VENV_PYTHON) -m ruff format $(SERVER)
else
	@$(VENV_PYTHON) -m ruff format $(SERVER)
endif
	@echo "  ✅ Formatting done!"

.PHONY: typecheck
typecheck: ## Run mypy type checker
	@echo "  🧐 Type-checking with mypy..."
ifdef HAS_UV
	@$(UV) run mypy $(SERVER) || $(VENV_PYTHON) -m mypy $(SERVER)
else
	@$(VENV_PYTHON) -m mypy $(SERVER)
endif

.PHONY: check
check: lint typecheck ## Run all code quality checks (lint + typecheck)

# =============================================================================
# TEST
# =============================================================================

.PHONY: test
test: ## Run all tests with pytest
	@echo "  🧪 Running tests..."
ifdef HAS_UV
	@$(UV) run pytest tests/ -v || $(VENV_PYTHON) -m pytest tests/ -v
else
	@$(VENV_PYTHON) -m pytest tests/ -v
endif

.PHONY: test-cov
test-cov: ## Run tests with coverage report
	@echo "  🧪 Running tests with coverage..."
ifdef HAS_UV
	@$(UV) run pytest tests/ -v --cov=server --cov-report=term-missing || \
		$(VENV_PYTHON) -m pytest tests/ -v --cov=server --cov-report=term-missing
else
	@$(VENV_PYTHON) -m pytest tests/ -v --cov=server --cov-report=term-missing
endif

# =============================================================================
# LOCK & EXPORT
# =============================================================================

.PHONY: lock
lock: ## Generate/update uv.lock file (uv only)
ifdef HAS_UV
	@echo "  🔒 Locking dependencies..."
	@$(UV) lock
	@echo "  ✅ uv.lock updated!"
else
	@echo "  ⚠️  uv not installed — cannot generate lockfile"
	@echo "     Install uv: curl -LsSf https://astral.sh/uv/install.sh | sh"
endif

.PHONY: export
export: ## Export locked deps to requirements.txt (uv) or freeze (pip)
ifdef HAS_UV
	@echo "  📄 Exporting requirements.txt from uv.lock..."
	@$(UV) export --no-hashes --no-dev -o requirements.txt
	@echo "  ✅ requirements.txt updated!"
else
	@echo "  📄 Freezing pip deps to requirements.txt..."
	@$(VENV_PIP) freeze > requirements.txt
	@echo "  ✅ requirements.txt updated!"
endif

# =============================================================================
# INFO & DIAGNOSTICS
# =============================================================================

.PHONY: info
info: ## Show project, Python, and tool version info
	@echo ""
	@echo "  ╔══════════════════════════════════════════╗"
	@echo "  ║         Project Info & Diagnostics       ║"
	@echo "  ╚══════════════════════════════════════════╝"
	@echo ""
	@echo "  📁 Project    : Bitbucket MCP Server"
	@echo "  📄 Server     : $(SERVER)"
	@echo "  🐍 Python     : $$($(PYTHON) --version 2>&1)"
ifdef HAS_UV
	@echo "  🚀 uv         : $$($(UV) --version)"
else
	@echo "  🚀 uv         : ❌ not installed (using pip)"
endif
	@if [ -f "$(VENV_PYTHON)" ]; then \
		echo "  🌐 Venv       : ✅ $(VENV_DIR)/  ($$($(VENV_PYTHON) --version))"; \
	else \
		echo "  🌐 Venv       : ❌ not created (run: make install)"; \
	fi
	@if [ -f "$(ENV_FILE)" ]; then \
		echo "  🔑 .env       : ✅ found"; \
	else \
		echo "  🔑 .env       : ❌ missing (run: make env)"; \
	fi
	@if [ -f "uv.lock" ]; then \
		echo "  🔒 Lockfile   : ✅ uv.lock"; \
	else \
		echo "  🔒 Lockfile   : ⚠️  none (run: make lock)"; \
	fi
	@echo ""
	@echo "  📦 Installed packages:"
	@if [ -f "$(VENV_PIP)" ]; then \
		$(VENV_PIP) list 2>/dev/null | grep -E "mcp|httpx" | awk '{printf "     %-20s %s\n", $$1, $$2}'; \
	else \
		echo "     (venv not set up yet)"; \
	fi
	@echo ""

# =============================================================================
# CLEAN
# =============================================================================

.PHONY: clean
clean: ## Remove Python cache files and build artifacts
	@echo "  🧹 Cleaning cache and build artifacts..."
	@find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	@find . -type f -name "*.pyc" -delete 2>/dev/null || true
	@find . -type f -name "*.pyo" -delete 2>/dev/null || true
	@find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	@find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	@find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
	@find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	@find . -type d -name "dist" -exec rm -rf {} + 2>/dev/null || true
	@find . -type d -name "build" -exec rm -rf {} + 2>/dev/null || true
	@echo "  ✅ Clean complete!"

.PHONY: clean-venv
clean-venv: ## Remove the virtual environment
	@echo "  🗑️  Removing $(VENV_DIR)/..."
	@rm -rf $(VENV_DIR)
	@echo "  ✅ Virtual environment removed!"

.PHONY: reset
reset: clean clean-venv ## Full reset: remove venv + all cache (keeps .env)
	@echo "  ♻️  Project fully reset (your .env is kept safe)"
	@echo "  👉 Run 'make install' to start fresh"

# =============================================================================
# CLAUDE CODE (TERMINAL) MCP HELPERS
# =============================================================================

.PHONY: claude-add
claude-add: ## Register this MCP server with Claude Code CLI (reads creds from .env)
	@if [ ! -f "$(ENV_FILE)" ]; then \
		echo "  ❌ No $(ENV_FILE) found. Run: make env"; \
		exit 1; \
	fi
	@if [ ! -f "$(VENV_PYTHON)" ]; then \
		echo "  ❌ No venv found. Run: make install"; \
		exit 1; \
	fi
	@if ! command -v claude > /dev/null 2>&1; then \
		echo "  ❌ claude CLI not found."; \
		echo "     Install it: npm install -g @anthropic-ai/claude-code"; \
		exit 1; \
	fi
	$(eval BB_USER := $(shell grep '^BITBUCKET_USERNAME=' $(ENV_FILE) | cut -d= -f2))
	$(eval BB_PASS := $(shell grep '^BITBUCKET_APP_PASSWORD=' $(ENV_FILE) | cut -d= -f2))
	@if [ -z "$(BB_USER)" ] || [ "$(BB_USER)" = "your_bitbucket_username" ]; then \
		echo "  ❌ BITBUCKET_USERNAME is not set in $(ENV_FILE)"; \
		exit 1; \
	fi
	@if [ -z "$(BB_PASS)" ] || [ "$(BB_PASS)" = "your_app_password_here" ]; then \
		echo "  ❌ BITBUCKET_APP_PASSWORD is not set in $(ENV_FILE)"; \
		exit 1; \
	fi
	@echo "  🔌 Registering Bitbucket MCP server with Claude Code (user scope)..."
	claude mcp add --scope user bitbucket \
		$(shell pwd)/$(VENV_PYTHON) \
		$(shell pwd)/$(SERVER) \
		-e BITBUCKET_USERNAME=$(BB_USER) \
		-e BITBUCKET_APP_PASSWORD=$(BB_PASS)
	@echo ""
	@echo "  ✅ Done! Verify with: make claude-list"
	@echo "  🔍 Check in session:  /mcp"
	@echo "  🚀 Start Claude:      claude"

.PHONY: claude-remove
claude-remove: ## Remove the Bitbucket MCP server from Claude Code CLI
	@echo "  🗑️  Removing bitbucket MCP from Claude Code..."
	claude mcp remove bitbucket
	@echo "  ✅ Removed!"

.PHONY: claude-list
claude-list: ## List all MCP servers registered with Claude Code
	@echo "  📋 Registered MCP servers:"
	claude mcp list

.PHONY: claude-status
claude-status: ## Show details of the registered Bitbucket MCP server
	claude mcp get bitbucket

.PHONY: config
config: ## Print the manual claude mcp add command with your real paths
	@if [ ! -f "$(ENV_FILE)" ]; then \
		echo "  ❌ No $(ENV_FILE) found. Run: make env first."; \
		exit 1; \
	fi
	$(eval BB_USER := $(shell grep '^BITBUCKET_USERNAME=' $(ENV_FILE) | cut -d= -f2))
	$(eval BB_PASS := $(shell grep '^BITBUCKET_APP_PASSWORD=' $(ENV_FILE) | cut -d= -f2))
	@echo ""
	@echo "  📋 Run this command to register with Claude Code:"
	@echo ""
	@echo "  claude mcp add bitbucket \\"
	@echo "    $(shell pwd)/$(VENV_PYTHON) \\"
	@echo "    $(shell pwd)/$(SERVER) \\"
	@echo "    -e BITBUCKET_USERNAME=$(BB_USER) \\"
	@echo "    -e BITBUCKET_APP_PASSWORD=*****(hidden)"
	@echo ""
	@echo "  💡 Or just run: make claude-add"
	@echo ""
