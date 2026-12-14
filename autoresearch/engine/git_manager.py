import os
import subprocess
from pathlib import Path

from .history import ResearchError

BASE = "version-16-codex"


def run(argv, root, *, limit=45, check=True):
    try:
        result = subprocess.run(argv, cwd=root, capture_output=True, text=True, timeout=limit, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ResearchError(f"{argv[0]} did not complete: {type(exc).__name__}") from exc
    if check and result.returncode:
        raise ResearchError(f"{argv[0]} {argv[1]} failed ({result.returncode}): {result.stderr.strip()[-450:]}")
    return result


def git(root, *args, check=True):
    return run(["git", *args], root, check=check).stdout.strip()


def base_commit(root, local=False):
    if local:
        return git(root, "rev-parse", f"refs/heads/{BASE}")
    git(root, "fetch", "--no-tags", "origin", f"+refs/heads/{BASE}:refs/remotes/origin/{BASE}")
    return git(root, "rev-parse", f"refs/remotes/origin/{BASE}")


def checkout(root, record, runtime, role):
    path = runtime / "worktrees" / record["id"] / role
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        if role == "baseline":
            git(root, "worktree", "add", "--detach", str(path), record["base"])
        else:
            branch = "experiment/" + record["id"]
            present = git(root, "branch", "--list", branch)
            args = [str(path), branch] if present else ["-b", branch, str(path), record["base"]]
            git(root, "worktree", "add", *args)
    expected = git(root, "rev-parse", "--path-format=absolute", "--git-common-dir")
    if git(path, "rev-parse", "--path-format=absolute", "--git-common-dir") != expected:
        raise ResearchError(f"Unexpected worktree at {path}")
    if role == "baseline":
        if git(path, "rev-parse", "HEAD") != record["base"]:
            raise ResearchError("Baseline checkout no longer matches the pinned commit")
    elif git(path, "branch", "--show-current") != "experiment/" + record["id"]:
        raise ResearchError("Candidate worktree is on the wrong branch")
    return path


def clean(path):
    if git(path, "status", "--porcelain", "--untracked-files=normal"):
        raise ResearchError(f"Commit or remove all worktree changes in {path}")


def candidate_diff(root, base, sha):
    if sha == base or run(["git", "merge-base", "--is-ancestor", base, sha], root, check=False).returncode:
        raise ResearchError("Candidate must descend from the pinned base and include a change")
    data = run(["git", "diff", "--name-status", "--no-renames", "-z", base, sha], root).stdout.split("\0")
    return dict(zip(data[1:-1:2], data[:-1:2], strict=True))


def protected_path(path):
    parts = Path(path).parts
    return (
        path.startswith(("autoresearch/", ".github/", ".agents/", ".claude/", "e2e/", "apps/"))
        or path in {
            "AGENTS.md", "CLAUDE.md", ".gitmodules", ".pre-commit-config.yaml", "CODEOWNERS",
            "frontend/vitest.config.js", "frontend/vite.config.js", "frontend/package.json", "package.json",
        }
        or any(part in {"tests", "fixtures", "test_records.json"} for part in parts)
        or Path(path).name.startswith("test_")
        or ".spec." in path
        or ".test." in path
    )


def scope_violation(diff, allowed):
    for path, status in diff.items():
        existing_test = (
            ("tests" in Path(path).parts or Path(path).name.startswith("test_") or ".spec." in path)
            and not path.startswith((".github/", "autoresearch/", ".agents/", ".claude/", "apps/"))
        )
        if protected_path(path) and not (existing_test and status == "A"):
            return f"Protected evaluation or policy path changed: {path}"
        if not any(path == scope or (scope.endswith("/") and path.startswith(scope)) for scope in allowed):
            return f"Path outside the frozen experiment scope: {path}"
    return ""


def safe_environment():
    keys = {
        "PATH", "LANG", "LC_ALL", "TZ", "LD_LIBRARY_PATH", "PYTHONUTF8",
        "YARN_CACHE_FOLDER", "npm_config_cache", "SYSTEMROOT",
    }
    return {key: os.environ[key] for key in keys if key in os.environ}
