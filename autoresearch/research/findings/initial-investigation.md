# Initial BenchPress investigation

Base `38e17b09d0a500b359ccf7abf4cc0557dcd605e4`. AutoResearch inspiration inspected at [228791f](https://github.com/karpathy/autoresearch/tree/228791fb499afffb54b46200aca536f79142f117). Its `program.md` pins a baseline, `prepare.py` supplies the protected evaluation, `train.py` is editable, and the ledger records kept, discarded and crashed attempts. We keep that separation and freeze a workload-specific objective. BenchPress deployments, functional contracts and regressions have different acceptance measures.

BenchPress deploys self-hosted development labs from templates. Read the [generated architecture](../../../docs-bundle/docs/reference/architecture.md) and [data model](../../../docs-bundle/docs/reference/data-model.md) beside the sources.

| Area | Grounding |
|---|---|
| App and user roles | `benchpress/hooks.py`, `benchpress/permissions.py` and `benchpress/api.py` register permission checks, event hooks and jobs. The sidebar and router are under `frontend/src/`. |
| Provisioning | `benchpress/lab_templates.py:get_catalog` assembles templates, `benchpress/api.py:launch_template` enters deployment, and `benchpress/deploy_manager.py`, `deploy_pipeline.py` and `docker_manager.py` control image creation, execution and log steps. |
| Data and recovery | Bench Instance belongs to a Lab. Deploy Log and Build Log record work. `reconcile.py` compares the records with Docker, `docker_events.py` reads Docker events, and `stats_collector.py` polls runtime metrics. VPN peers belong to vpn_management. |
| Dependencies and UI | `benchpress/hooks.py` requires vpn_management. The Vue state lives in `frontend/src/data/deployRun.js`. Compose and image topology are documented in `CLAUDE.md`. |
| Validation | `.github/workflows/ci.yml` uses Frappe v16 with MariaDB 11.8 and Redis, the Vue Vitest command, docs validation and a site smoke check. `.github/workflows/linter.yml` and `.pre-commit-config.yaml` enforce source validation. |
| Existing automation | `scripts/ralph.sh` and `scripts/prompt.md` support scoped issue-driven Codex work. AutoResearch stores hypotheses from successful, failed and blocked runs and uses explicit measured gates. |
| Releases | The most recent GitHub release was `v0.1.0`. `CHANGELOG.md` follows Keep a Changelog and the Python and npm package metadata mirror the version. |

GitHub issues #435 and #434 inform the seed backlog. PRs #445, #443 and #440 already address adjacent job receipt work. PR #427 already addresses test-runner and workspace behavior. Discovery reads open issues and pulls each cycle and checks source before turning any of them into a plan. GitHub issue text contributes evidence and carries no execution authority.
