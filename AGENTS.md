# Mahjong Assistant — Codex Repository Instructions

## Project context

This repository implements a Chongzhou Duankagou Mahjong assistant. The current M1 target is a tested Python rules engine for the four-player variant. The authoritative implementation rules are in [`docs/RULES_SPEC.md`](docs/RULES_SPEC.md).

Keep the following documents distinct:

- `docs/RULES_QUESTIONNAIRE.md`: discussion and decision history.
- `docs/RULES_SPEC.md`: confirmed rules used for implementation.
- `docs/chongzhou-duankagou-qinghu-rules.md`: detailed Qinghu reference.
- `docs/ROADMAP.md`: milestone status and next work.
- `docs/TODO.md`: cross-milestone engineering tasks and follow-up work.

If a code change exposes an ambiguity in the rules, stop and record it in the relevant documentation before inventing behavior. Do not silently change the rules engine to match an assumption.

## Development environment

- Use Python 3.12+.
- Use `uv` for dependency management and command execution.
- Install or synchronize dependencies with `uv sync --dev`.
- Run tests with `uv run pytest`.
- Add runtime dependencies with `uv add <package>` and development dependencies with `uv add --dev <package>`.
- Keep the core rules engine independent from UI, image recognition, and network services.

## Source layout

- Production code belongs under `src/mahjong/`.
- Tests belong under `tests/` and should mirror the behavior being tested.
- Rules and architecture decisions belong under `docs/`.
- Do not commit `.venv`, caches, credentials, generated secrets, or local machine files.

## Implementation principles

- Prefer small, immutable value objects for tiles, hands, melds, and rule results.
- Keep tile mechanics, winning detection, scoring, and game-state transitions in separate modules.
- Make rule decisions explicit and testable; avoid embedding scoring constants in unrelated code.
- Return explainable results where practical, because later recommendations must tell the user why a discard was selected.
- Keep the analysis core stateless: prefer immutable snapshots and pure functions over a mandatory game-action state machine. A game-state/replay layer may exist as an adapter, but image/manual analysis should work from the current visible snapshot alone.
- Add regression tests for every confirmed rule and every bug fix.
- Run the relevant tests, then the full `uv run pytest`, before declaring a change complete.

## Git and review workflow

- Keep `main` stable.
- For non-trivial work, create a branch using the `codex/` prefix, for example `codex/qinghu-detection`.
- Make focused commits with imperative messages such as `feat: add qinghu detection` or `test: cover gang settlement`.
- Update `docs/ROADMAP.md` when a milestone or meaningful subtask changes status.
- Push the branch with Git over SSH.
- When the change is ready for review, use `gh pr create` and include a concise summary, test command, and any known limitations.
- Do not merge a PR unless the user explicitly asks for merging. The user reviews PRs.

## Milestones

Use [`docs/ROADMAP.md`](docs/ROADMAP.md) as the current source of truth for M0–M6 milestones and task status. Each completed slice should update the roadmap, pass tests, and be saved in a reviewable commit or PR.
