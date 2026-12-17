<div align="center">

<h1><img src="assets/logo.svg" alt="" height="34">&nbsp;WatchYourSTEP</h1>

<h3>A Reference-Free Benchmark for Mechanical Assemblies</h3>

Maximilian Leutschafft, [Angela Dai](https://www.3dunderstanding.org/)<br>
Technical University of Munich

[**Project page**](https://maxileutschafft.github.io/WatchYourStep/) &nbsp;·&nbsp; [**Paper**](https://arxiv.org/abs/2612.26367) &nbsp;·&nbsp; [**Tasks**](../../releases/latest) &nbsp;·&nbsp; [**Submission**](https://maxileutschafft.github.io/WatchYourStep/#submit)

<img src="assets/teaser.jpg" alt="Exploded view of a two-stage planetary drive built for a WatchYourSTEP task" width="100%">

</div>

WatchYourSTEP is a set of 20 open-ended mechanical design tasks, from a hydraulic
pump to a planetary drive. An agent hands in **one STEP file** per task: the
complete assembly, with every part as a named solid and standard parts at their
catalogue dimensions. A deterministic validator checks how the assembly behaves:
whether it moves as intended, carries its loads, can be assembled, and follows
machine-design rules. No reference solution or AI judge is involved. The
validator runs on the benchmark server. This repository holds everything else.

| Folder | Contents |
|---|---|
| `tasks/` | the 20 tasks: `task.md`, `figure1_schematic.png`, `case.json` (also as `tasks.zip` in the [latest release](../../releases/latest)) |
| `catalog/`, `agent_lib/` | the parts catalogue and `fab`, the agent's helper library (`catalog_query`, `insert_part`, `export`) |
| `wys/` | the harness (`python -m wys.run`) and the submission client (`python -m wys.submit`) |
| `prompts/`, `variants/` | every text the agent is given, and the six harness variants |

## Quick start

Requirements: Python 3.11, [uv](https://docs.astral.sh/uv/), [OpenCode](https://opencode.ai)
(`npm i -g opencode-ai@1.19.5`), and macOS or Linux (x86-64). On Windows, use WSL2.
The agent's commands run sandboxed: on macOS with the built-in `sandbox-exec`, on Linux with
bubblewrap (Debian/Ubuntu: `sudo apt install bubblewrap libgl1 libegl1`).

```bash
git clone https://github.com/maxileutschafft/WatchYourStep-code && cd WatchYourStep-code
uv venv .venv --python 3.11
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python -m wys.variants build-env cad-2026-11   # the agent's sandbox environment
.venv/bin/python -m wys.opencode_runner login            # once per model provider
.venv/bin/python -m wys.opencode_runner pin-models       # pins OpenCode's model list for every run
```

Run an agent on a task, then submit the hand-in:

```bash
.venv/bin/python -m wys.run --task hand_screw_press
.venv/bin/python -m wys.run --task SL-02 --variant checklist_high --model openai/gpt-6-astra
.venv/bin/python -m wys.submit --name "My agent" --task hand_screw_press <run>/final/assembly.step
```

## The harness

One agent call per task. The agent CLI gets none of your own settings, instructions,
memory, skills or project files, only its login. The agent works in a workspace
with these tools:

- `read_file` and `write_file` (the task and catalogue are read-only inputs)
- `run`: a sandboxed shell (no network, nothing outside the workspace) with build123d 0.12 and the `fab` helpers
- `view`: renders any STEP file in the workspace, cut open or see-through
- web search and fetch
- in some variants, six geometric queries (`contacts`, `move_test`, `removal_directions`,
  `tool_access`, `interference`, `measure`)

When the call ends, `handin/assembly.step` is the hand-in, as it is at that point.
The agent gets no rules, checks or follow-up messages on top.

**Agent CLI.** OpenCode is the default. `--harness claude` uses Claude Code
(`claude -p`) and `--harness codex` uses Codex (`codex exec`). The default lives
in `config.toml` (`[harness] agent`). Models are given as OpenCode's `provider/model`;
a bare `claude-*` or `gpt-*` name gets `anthropic/` or `openai/` added.

**Variants.** These are the prompt variations from the paper (`variants/<name>/variant.toml`):

| Variant | Effort | Adds |
|---|---|---|
| `base_medium` (default) | medium | the role and research line (in every variant) |
| `base_high` | high | – |
| `checklist_high` | high | the design rules in words (what and why, no thresholds) |
| `tools_high` | high | the six geometric queries |
| `checklist_tools_high` | high | both |
| `plan_log_high` | high | both, plus a construction plan and a check log |

Each run writes a folder `~/wys/runs/<task>/<variant>/<timestamp>_<model>_<harness>/`.
It holds the hand-in (`final/assembly.step`) and a live `report.html` showing
every tool call, image and agent message.

## Submit

You can use any agent or CAD tool that writes STEP. Each file needs one solid per
part, named after the part. Tasks with gears ask for the gear data in the gear
names. Upload single files or a zip with the form on the
[project page](https://maxileutschafft.github.io/WatchYourStep/#submit), or with the
client (Python standard library only; it uses the public server, `--server` or `$WYS_SERVER` override it):

```bash
.venv/bin/python -m wys.submit --name "My agent" my_runs.zip
```

In a zip, name each file `<task>/<run>.step`, `<task>.step` or `<task id>_<anything>.step`. Several files for the same task count as several runs. Every submission is private
and gets its own results page. Once every task has a validated run, you can request a
listing on the leaderboard from that page.

## Citation

```bibtex
@misc{leutschafft2026llmagentsdesignreal,
      title={Can LLM Agents Design Real Machines? A Reference-Free Benchmark for Mechanical Assemblies}, 
      author={Maximilian Leutschafft and Angela Dai},
      year={2026},
      eprint={2612.26367},
      archivePrefix={arXiv},
      primaryClass={cs.AI},
      url={https://arxiv.org/abs/2612.26367}, 
}
```
