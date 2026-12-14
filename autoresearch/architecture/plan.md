# BenchPress AutoResearch design

![Research cycle and publication gates](cycle.png)

[Editable Excalidraw source](cycle.excalidraw) · [Builder](build.py)

One Codex session makes research decisions and edits candidate code. A Python CLI measures Git commits, evaluates a frozen plan, records evidence and generates reports. GitHub supplies independent review and CI evidence for the exact commit. This workflow runs outside the BenchPress control plane and adds no DocTypes, scheduler hooks, endpoints or database migrations.

## Repository seams

- Study self-hosted lab deployment through `benchpress/api.py`, `deploy_manager.py`, `deploy_pipeline.py`, and `docker_manager.py`. The deployment UI consumes the steps in `frontend/src/data/deployRun.js`. Log replay is a first deterministic benchmark and exercises the real log parser on synthetic data.
- Reuse `bench --site … run-tests --app benchpress`, Vue Vitest, docs lint, and existing pre-commit and CI. Frappe deployment integration needs local MariaDB, Redis and Frappe v16. Provisioning latency also needs a development Docker stack and representative lab templates.
- `scripts/ralph.sh` and `scripts/prompt.md` already carry issue-driven execution. This workflow uses a separate daily Codex session because it selects measured hypotheses and must keep failed attempts across sessions. It uses Git and JSON instead of adding application state or a service.

## Experiment lifecycle

Pin the latest autonomous base and choose one opportunity. The plan names the primary metric or assertion, minimum effect, noise policy, mandatory checks, allowed scope and review requirements. Store it before baseline. Collect baseline and candidate measurements against separate worktrees. The controller loads workloads from a distinct trusted checkout and rejects changes to existing tests, policy, harness and CI. A literal assertion sentinel distinguishes a baseline regression from collection failure. Bounded subprocesses run with a reduced environment. They share the development executor's filesystem and identity. Only repository-owned code may run there and the environment must exclude production secrets.

One active record, one run per date, atomic JSON updates and a reconciled append-only TSV guard repeat execution. A resume reads the pinned commits and previous stage. Publishing an experiment uses exact Git SHAs and checks GitHub's target, CI, and independent review. GitHub write access or branch-protection evidence missing leaves the change pending. Releases use a unique experimental tag tied to a verified merge and run only from an explicit post-merge reconciliation step. A release event triggers no research code.

## State and ownership

The plan, measurements and proofs live in one JSON record per experiment. Git maintains the research memory branch independently of the product integration branch. Compare-and-swap publication uses ordinary non-fast-forward rejection. Pending approved candidates remain visible until publication is closed. A rejection preserves its record before any cleanup. Reports and the local dashboard expose reviewed summaries, commit SHAs, timings, verdicts, and trusted GitHub links. Process output stays out of stored evidence by default. Memory and screenshots may be public if committed to the public repository. Use synthetic evidence and exclude tokens, credentials and customer data. Local dashboard readers see only the generated snapshot.

## Alternatives

A Frappe DocType would tie research availability to a running product instance and its database. An external queue or LLM service would add infrastructure and usage cost. A shared checkout would make baseline and candidate evidence sensitive to working-tree edits. Two disposable worktrees and a Git-backed record cover this volume with an explicit recovery path.

## Design review

| Lens | Verdict | Evidence |
|---|---|---|
| Seams and reuse | APPROVE | BenchPress interfaces stay outside the engine. The benchmark reuses the actual parser and existing application test entry points. |
| Failure and scale | APPROVE | One experiment and bounded subprocess budgets. Commit-backed worktrees, persistent checkpoints, Git compare-and-swap and a recoverable ledger make retries observable. |
| Data and privacy | APPROVE | Synthetic workloads, reduced subprocess environment, scrubbed reports and a development-only trust boundary. |

Reviewed in this Codex session. Code claims checked against `benchpress/deploy_pipeline.py` (`scan_log`), `benchpress/hooks.py` (`doc_events`, `scheduler_events`), `frontend/src/data/deployRun.js`, `scripts/ralph.sh`, and `.github/workflows/ci.yml`.
