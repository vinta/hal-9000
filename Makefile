.PHONY: help install lint lint-python lint-ansible lint-claude-code-mods format test test-python test-system-python test-claude-code-mods scan-secrets scan-secrets-history hal-completion

help: ## Show this help message
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Targets:'
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  %-35s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

install: ## Install dependencies and setup pre-commit hooks
	uv sync --locked
	uv audit
	HOMEBREW_NO_AUTO_UPDATE=1 HOMEBREW_NO_INSTALL_UPGRADE=1 brew install --quiet betterleaks
	uv run pre-commit install

lint: lint-python lint-ansible lint-claude-code-mods ## Run all linters

lint-python: ## Run ruff formatter check, linter, type checker, and system python3 compatibility check
	uv run ruff format --check .
	uv run ruff check .
	uv run ty check
	uv run vermin -t=3.9 --eval-annotations --no-parse-comments --no-tips --hidden --exclude 'typing.NotRequired' bin/ dotfiles/ plugins/ skills/

lint-ansible: ## Run ansible-lint and a playbook syntax check
	ANSIBLE_COLLECTIONS_PATH="$(wildcard $(shell brew --prefix ansible)/libexec/lib/python3.*/site-packages)" uv run ansible-lint -q playbooks/
	cd playbooks && ansible-playbook site.yml --syntax-check

lint-claude-code-mods: ## Validate the marketplace and every plugin with claude plugin validate --strict
	for dir in . skills $(patsubst %/.claude-plugin/plugin.json,%,$(wildcard plugins/*/.claude-plugin/plugin.json)); do claude plugin validate --strict $$dir || exit 1; done

format: ## Auto-format and fix lint issues
	uv run ruff format .
	uv run ruff check --fix .

test: test-python test-system-python test-claude-code-mods ## Run all tests

test-python: ## Run pytest
	uv run pytest -v

test-system-python: ## Run pytest under the Python version macOS ships
	uv run --no-project --python 3.9.6 --with pytest==8.4.2 pytest tests/ -q

test-claude-code-mods: ## Run every mod's claude plugin test
	for mod in $(wildcard plugins/*/tests); do claude plugin test $$(dirname $$mod) || exit 1; done

scan-secrets: ## Scan the working tree for secrets
	betterleaks dir . --verbose --no-banner

scan-secrets-history: ## Scan full git history for secrets
	betterleaks git . --verbose --no-banner

hal-completion: ## Regenerate zsh completion script for hal
	uv run python scripts/generate-zsh-completion.py
