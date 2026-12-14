# BenchPress AutoResearch

AutoResearch is a Python 3.11+ command-line tool and a daily Codex workflow. The engine needs Git and the Python standard library. BenchPress validations use the repository's own Python, Bench and Node environments. The platform's authenticated Codex session supplies reasoning. No LLM credentials are needed by the engine.

[Research program](program.md) · [Architecture](architecture/plan.md) · [Initial source findings](research/findings/initial-investigation.md) · [Research backlog](research/backlog.json)

## Run a cycle

Run commands from the root of the controller checkout, which should track the reviewed head of `origin/version-16-codex`. The bootstrap PR must land before initializing shared memory. The command creates a detached checkout of the dedicated `autoresearch-memory` ref. A normal push rejects publication races. All product changes move through a PR.

```sh
python -m autoresearch memory-sync
python -m autoresearch status
python -m autoresearch discover --online
python -m autoresearch opportunity /tmp/opportunity.json
python -m autoresearch start /tmp/plan.json
python -m autoresearch memory-publish
python -m autoresearch prepare <id> --baseline
python -m autoresearch baseline <id>
python -m autoresearch prepare <id>
python -m autoresearch candidate <id>
python -m autoresearch decide <id> /tmp/review.json
python -m autoresearch report
python -m autoresearch dashboard
python -m autoresearch memory-publish
```

Use the path returned by `prepare` to set up its local services or edit the candidate. Commit candidate revisions in that worktree. Include only files allowed by the frozen plan. `status` returns the stage, SHA, paths, checks and decisions. The candidate check rejects changes to protected files and tests. Newly added regression tests are allowed inside the frozen scope. If a terminal check fails, the ledger keeps the reason and evidence. `cleanup` removes clean terminal worktrees and leaves candidate commits reachable via the experiment branch.

A live experiment requires shared memory and checks for an open autonomous PR. For pilot work, use `--runtime /absolute/disposable-directory --state /absolute/research-directory` before the subcommand. Seed its `backlog.json` from the repo and append `--local-base` to `start`. This mode reads a local `version-16-codex` branch and forbids product shipping. Freeze the trust checkout during both arms. For two separate research executors, the published plan is the shared reservation. Persist each stage before continuing.

## Plans and checks

Copy [the pilot plan](research/findings/pilot-plan.json) as a schema example. `scope` accepts exact paths and directory prefixes ending in `/`. The minimum improvement is a percent reduction in the primary median. Use `max_regression_pct` for every secondary metric. Each metric run records raw samples, median, p95 and median absolute deviation. Acceptance requires the gain to meet the minimum and exceed twice the noisier arm's median absolute deviation as a percentage of its median. Use the same resource allocation and cache protocol for both runs. The current metrics minimize elapsed time.

| Check | Workload | Requirements |
|---|---|---|
| `deploy-log` | Twenty-five replays per batch of complete, failed and legacy synthetic deployment logs. Two warm-ups, eleven measured batches. | Set `BP_AR_PYTHON` to a trusted Python with the existing Frappe dependencies installed. Runs the real `scan_log` from each checkout. |
| `deploy-log-contract` | Completion, failures, legacy markers and empty input | Same Python as the metric |
| `frappe` | `bench --site <site> run-tests --app benchpress` | Configure `BP_AR_BASELINE_BENCH`, `BP_AR_CANDIDATE_BENCH`, `BP_AR_BASELINE_SITE`, `BP_AR_CANDIDATE_SITE`. Each bench must point to its own checkout and use local services and distinct `bp_ar_*` databases. The related app source revisions must match. |
| `frontend` | Existing Vitest suite | Install frontend dependencies in both checkouts using the locked dependency set. |
| `docs` | Existing docs lint | Install root npm dependencies in both checkouts with the lockfile. |
| `contract` | Frozen Python acceptance fixture for a functional change | Pass `start --contract /absolute/fixture.py`. The script receives the checkout path. A proven baseline regression prints a line exactly `BP_AR_ASSERTION_FAILED` and exits 3. A candidate that meets the contract exits 0. All other baseline results block evaluation. |

The Frappe suites, integration benchmarks and browser review must run against synthetic environments. Process output is kept out of durable research artifacts. Git worktrees isolate the source and the subprocess environment is reduced. They share the development executor, so only reviewed repository code and contracts are eligible to run. Continuous provisioning throughput and end-to-end Docker timing still need representative disposable infrastructure.

## Local review and shipping

The review artifact requires `sha`, `verdict` (`APPROVE`, `REQUEST CHANGES` or `BLOCKED`), `summary` and `lesson`. Frappe diffs require `implementer`, `tester` and `frappe_reviewer`. Rendered diffs require `visual_verdict: LGTM` and a list of committed `screenshots`. A new screen can explain the missing baseline with `new_screen`. Include `owner_decision` and `user_guide` evidence when required by the plan. Include `skills` and `next_opportunity` in the daily report.

For eligible remote experiments, `publish <id> /tmp/pr.json` expects a Conventional Commit `title` and `points` with two user-facing sentences. `pr-status <id>` refreshes GitHub evidence. The `merge` command requires the expected SHA, clean merge state, strict branch protection with stale review dismissal and enforced checks, successful required runs from their configured apps, and an independent collaborator's exact-head GitHub review. Native auto-merge is used where enabled. A verified branch-protected merge uses an expected SHA. Missing GitHub protection evidence blocks merging.

`release <id>` checks the merged PR, its merge commit on the autonomous branch and the changelog. It creates or reconciles a unique experimental pre-release with the configured SemVer prefix. The release step runs as part of daily reconciliation, and no release event triggers another research session. Screenshot links use the exact candidate SHA and protected merge commits retain that SHA in history.

## Research history

- `research/backlog.json` holds evidence, opportunities and priority inputs.
- `research/experiments/` holds resumable records. `research/results.tsv` appends terminal decisions. Later shipping updates remain in the corresponding JSON record.
- `research/findings/` and `research/decisions/` retain environment checks and owner decisions.
- `research/daily_reports/` and the generated `autoresearch/dashboard.html` expose durable snapshots. Open the self-contained HTML locally or pass an alternative output path to `dashboard`.

## Daily task

Use one daily Codex task in Benchbase, medium reasoning if available, at 09:00 Asia/Kolkata. The exact [task prompt](schedule.md) is suitable for the recurring task editor. If branch protection or independent approvals are unavailable, the research and PR path can proceed while merging waits for the required evidence.
