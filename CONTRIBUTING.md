# Contributing

Guidelines for contributing to the Binance Futures Testnet Trading Bot.

---

## -> Commit messages

Write commit messages in the **imperative mood** (as if giving an instruction), with a
concise subject line of 50 characters or less. Add a body when the change needs
explanation of *why*, not just *what*.

Good examples for this project:

```
Validate symbols against alphanumeric format
Add STOP_MARKET order support
Fix Binance error-code detection in client
```

Avoid vague messages like "edited readme file" or "fixes" — they give reviewers and future
readers nothing to work with.

### Optional prefixes

Conventional-Commits-style prefixes are encouraged but not required:

- `feat:` — a new feature (e.g. `feat: add STOP_MARKET order support`)
- `fix:` — a bug fix (e.g. `fix: correct Binance error-code detection`)
- `docs:` — documentation only
- `test:` — adding or updating tests
- `chore:` — tooling, dependencies, CI, or other non-source changes

---

## -> Before pushing

Install the dev dependencies and run tests and lint locally:

```bash
pip install -e ".[dev]"
pytest -q
ruff check .
```

Both must pass before opening a PR — CI runs the same checks on every push and pull
request to `main`.

---

## -> Branch / PR flow

1. Create a feature branch off `main` (e.g. `fix/symbol-validation`).
2. Make your change, keeping commits focused and messages descriptive (see above).
3. Run tests and lint locally.
4. Push the branch and open a PR against `main`.
5. Ensure CI is green before requesting review/merge.
