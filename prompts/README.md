# Prompts

Everything the harness agent is told, kept apart from the code that sends it
(`wys/prompts.py` loads these files).

```
prompts/
  harness/      the construction agent in its Python workspace (wys/run.py)
    tools/      one description per base tool: read_file, write_file, run, view
    queries/    the geometric queries of a variant (wys/geo_tools.py, geoquery/)
    plan_log/   the plan and check-log text of the variant plan_log_high
```

## Conventions

- `<!-- notes -->` are for the people editing the prompt and are stripped
  before a model sees the text.
- `{{name}}` is a slot the code fills; the loader refuses a file whose slots
  do not match what the code passes.
- `README.md` files are documentation and are never loaded.

## What the agent receives

System prompt: the agent CLI's own plus `harness/mcp_instructions.md`.
Tools: `read_file`, `write_file`, `run`, `view` (`harness/tools/*.md`), a
variant's query tools (`harness/queries/*.md`) and WebSearch/WebFetch
(config.toml `[harness] web_access`).
Opening message, joined with blank lines: the variant's `prepend` texts,
`primer`, `task` (with the task's task.md), its `after_task` texts,
`web_access` (when on), `kickoff`. One agent call, no follow-up messages.

Variant texts: `harness/role_research.md` (prepended by all six variants),
`harness/design_checks.md` (checklist_high, checklist_tools_high,
plan_log_high), `harness/plan_log/plan_log.md` (plan_log_high).
