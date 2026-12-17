# AGENTS.md

Read this file before you change the repository. These rules apply to humans and to AI agents.

## Mandatory rules

Read the rule file for your task before you write code. The rule files are the source of truth. Every change must obey them. Run the `Checks` of each area that you changed. The rules are shared with the slide deck repository: change both together.

| Area | Index | Apply it when |
|---|---|---|
| Common | [docs/rules/common/](./docs/rules/common/README.md) | Always: commits, documentation, definition of done, writing rules. |
| Python | [docs/rules/python/](./docs/rules/python/README.md) | You write Python. The OOP method placement rule is non-negotiable. |
| AI | [docs/rules/ai/](./docs/rules/ai/README.md) | You write agents, tools, or run contexts with the OpenAI Agents SDK. |

Where a rule is silent, follow the code of the slide deck repository.

For this first phase there are no tests (`pytest`). Do not add module docstrings. Add a function docstring only when the name does not say enough.

## Project documents

Read [docs/architecture.md](./docs/architecture.md) before you change more than one module, and update it with the change.

## Commands

```bash
uv run ruff check
uv run ruff format --check
uv run ty check
uv run lint-imports
```
