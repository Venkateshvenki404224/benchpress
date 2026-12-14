import json
import re
import urllib.request
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import quote

from .git_manager import BASE, base_commit, git, run
from .history import ResearchError

PR_FIELDS = (
	"number,url,state,baseRefName,headRefName,headRefOid,author,reviewDecision,reviewRequests,"
	"statusCheckRollup,mergeStateStatus,mergeCommit,reviews,autoMergeRequest,body,isDraft"
)


def gh(root, *args):
	return run(["gh", *args], root, limit=60).stdout.strip()


def api(root, repository, resource=""):
	return json.loads(gh(root, "api", f"repos/{repository}{resource}"))


def assert_remote(root, config):
	if config["branch"] != BASE:
		raise ResearchError("Only version-16-codex is a shipping target")
	origin = git(root, "remote", "get-url", "origin").removesuffix(".git")
	if origin not in {f"https://github.com/{config['repository']}", f"git@github.com:{config['repository']}"}:
		raise ResearchError("Origin differs from the configured GitHub repository")


def pull(root, config, number):
	return json.loads(
		gh(root, "pr", "view", str(number), "--repo", config["repository"], "--json", PR_FIELDS)
	)


def matching_pull(record, pr):
	return (
		pr["baseRefName"] == BASE
		and pr["headRefName"] == "experiment/" + record["id"]
		and pr["headRefOid"] == record["candidate_sha"]
	)


def screenshot_urls(config, record):
	return [
		f"https://github.com/{config['repository']}/blob/{record['candidate_sha']}/{quote(path, safe='/')}?raw=1"
		for path in record["review"].get("screenshots", [])
	]


def verify_images(urls):
	for url in urls:
		try:
			with urllib.request.urlopen(url, timeout=15) as response:
				if (
					response.headers.get_content_type() != "image/png"
					or response.read(8) != b"\x89PNG\r\n\x1a\n"
				):
					raise ResearchError("Screenshot URL did not return a PNG")
		except OSError as exc:
			raise ResearchError("Screenshot URL could not be verified") from exc


def publish(root, config, record, title, text):
	assert_remote(root, config)
	if record["local"] or record["stage"] != "accepted":
		raise ResearchError("Only an accepted remote experiment can open a product pull request")
	if not re.fullmatch(r"(perf|fix|feat|refactor|docs|test|chore)\([a-z0-9-]+\): [^\r\n]{4,100}", title):
		raise ResearchError("Use a Conventional Commit PR title")
	if (
		not isinstance(text, list)
		or len(text) != 2
		or any(not isinstance(line, str) or not line.strip() or "\n" in line or "<" in line for line in text)
	):
		raise ResearchError("Provide two single-line user-facing PR points")
	branch = "experiment/" + record["id"]
	open_prs = json.loads(
		gh(
			root,
			"pr",
			"list",
			"--base",
			BASE,
			"--state",
			"open",
			"--repo",
			config["repository"],
			"--json",
			"number,headRefName",
			"--limit",
			"100",
		)
	)
	if open_prs:
		if len(open_prs) == 1 and open_prs[0]["headRefName"] == branch:
			pr = pull(root, config, open_prs[0]["number"])
			if matching_pull(record, pr):
				verify_images(screenshot_urls(config, record))
				return shipping(pr)
		raise ResearchError("Resolve the open autonomous pull request before publishing")
	if base_commit(root) != record["base"]:
		raise ResearchError("Autonomous base advanced; a fresh experiment is required")
	git(root, "push", "origin", f"{record['candidate_sha']}:refs/heads/{branch}")
	urls = screenshot_urls(config, record)
	verify_images(urls)
	body = f"1. {text[0]}\n2. {text[1]}\n"
	for url in urls:
		body += f'\n<img src="{url}" width="700">\n'
	with TemporaryDirectory(prefix="bp-ar-pr-") as folder:
		path = Path(folder) / "pr.md"
		path.write_text(body)
		url = gh(
			root,
			"pr",
			"create",
			"--repo",
			config["repository"],
			"--base",
			BASE,
			"--head",
			branch,
			"--title",
			title,
			"--body-file",
			str(path),
		)
	pr = pull(root, config, url)
	if not matching_pull(record, pr) or pr["body"].strip() != body.strip():
		raise ResearchError("Read-back did not match the pull request request")
	return shipping(pr)


def shipping(pr):
	return {
		"number": pr["number"],
		"url": pr["url"],
		"status": pr["state"].lower(),
		"checks": [
			{
				"name": item.get("name", item.get("context")),
				"result": item.get("conclusion") or item.get("state") or item.get("status"),
			}
			for item in pr.get("statusCheckRollup", [])
		],
		"merge_commit": (pr.get("mergeCommit") or {}).get("oid"),
		"auto_merge": bool(pr.get("autoMergeRequest")),
	}


def verify_protection(root, config):
	repository = config["repository"]
	branch = api(root, repository, f"/branches/{BASE}")
	if branch.get("protected") is not True:
		raise ResearchError("Autonomous branch protection is disabled")
	settings = api(root, repository, f"/branches/{BASE}/protection")
	reviews = settings.get("required_pull_request_reviews") or {}
	checks = settings.get("required_status_checks") or {}
	contexts = {(item["context"], item.get("app_id")) for item in checks.get("checks", [])}
	recorded_contexts = {name for name, _ in contexts}
	contexts |= {(name, None) for name in checks.get("contexts", []) if name not in recorded_contexts}
	if not (
		reviews.get("required_approving_review_count", 0) >= 1
		and reviews.get("dismiss_stale_reviews") is True
		and (settings.get("enforce_admins") or {}).get("enabled") is True
		and checks.get("strict") is True
		and contexts
	):
		raise ResearchError(
			"Required strict CI, stale-review dismissal and enforced independent review are missing"
		)
	return contexts


def verify_check_runs(root, config, sha, contexts):
	for name, app_id in contexts:
		suffix = f"/commits/{sha}/check-runs?filter=latest&per_page=100&check_name={quote(name, safe='')}"
		runs = api(root, config["repository"], suffix)["check_runs"]
		successful = any(
			item["name"] == name
			and item["head_sha"] == sha
			and item["conclusion"] == "success"
			and (app_id in (None, -1) or (item.get("app") or {}).get("id") == app_id)
			for item in runs
		)
		if not successful:
			raise ResearchError(f"Required check {name} has no verified successful run on the candidate")


def independent_review(pr, viewer):
	latest = {}
	for review in sorted(pr.get("reviews", []), key=lambda item: item.get("submittedAt") or ""):
		author = (review.get("author") or {}).get("login")
		if author and review.get("state") in {"APPROVED", "CHANGES_REQUESTED", "DISMISSED"}:
			latest[author] = review
	return pr["reviewDecision"] == "APPROVED" and any(
		author not in {pr["author"]["login"], viewer}
		and review["state"] == "APPROVED"
		and (review.get("commit") or {}).get("oid") == pr["headRefOid"]
		and review.get("authorAssociation") in {"OWNER", "MEMBER", "COLLABORATOR"}
		for author, review in latest.items()
	)


def merge(root, config, record, pr):
	assert_remote(root, config)
	plan = record["plan"]
	if record["local"] or record["stage"] != "accepted" or not matching_pull(record, pr):
		raise ResearchError("Pull request does not match an accepted remote experiment")
	if plan["risk"] != "low" or plan["category"] == "security" or plan["architecture"]:
		raise ResearchError("The change requires owner review")
	if pr["state"] != "OPEN" or pr["isDraft"] or pr["mergeStateStatus"] != "CLEAN":
		raise ResearchError("The pull request is not ready to merge")
	contexts = verify_protection(root, config)
	viewer = json.loads(gh(root, "api", "user"))["login"]
	if not independent_review(pr, viewer):
		raise ResearchError("An independent GitHub review of this exact candidate is required")
	verify_check_runs(root, config, record["candidate_sha"], contexts)
	if any(item["result"] not in {"SUCCESS", "SKIPPED", "NEUTRAL"} for item in shipping(pr)["checks"]):
		raise ResearchError("At least one reported check is pending or failed")
	verify_images(screenshot_urls(config, record))
	remote = api(root, config["repository"])
	args = ["--auto"] if remote.get("allow_auto_merge") else []
	gh(
		root,
		"pr",
		"merge",
		str(pr["number"]),
		"--repo",
		config["repository"],
		"--merge",
		"--match-head-commit",
		record["candidate_sha"],
		*args,
	)
	return shipping(pull(root, config, pr["number"]))


def publish_release(root, config, record, pr):
	assert_remote(root, config)
	release = record.get("release")
	if release:
		return release
	if (
		record["local"]
		or record["stage"] != "accepted"
		or not record["plan"]["release"]
		or record["plan"]["category"] == "security"
		or not matching_pull(record, pr)
		or pr["state"] != "MERGED"
	):
		raise ResearchError("A merged release-eligible experiment is required")
	sha = (pr.get("mergeCommit") or {}).get("oid")
	if not re.fullmatch(r"[a-f0-9]{40}", sha or ""):
		raise ResearchError("GitHub did not provide a merge commit")
	target = base_commit(root)
	if run(["git", "merge-base", "--is-ancestor", sha, target], root, check=False).returncode:
		raise ResearchError("Merge commit is not on the autonomous branch")
	changelog = git(root, "diff", f"{sha}^", sha, "--", "CHANGELOG.md")
	added = [
		line[1:] for line in changelog.splitlines() if line.startswith("+") and not line.startswith("+++")
	]
	if not any(line.startswith("- ") for line in added):
		raise ResearchError("The merge needs a product changelog entry")
	tag = f"{config['release_prefix']}.{pr['number']}.g{sha[:12]}"
	remote_ref = git(root, "ls-remote", "origin", f"refs/tags/{tag}")
	if remote_ref and remote_ref.split()[0] != sha:
		raise ResearchError("The experimental tag already points to another commit")
	repository = config["repository"]
	try:
		release = api(root, repository, f"/releases/tags/{tag}")
	except ResearchError as exc:
		if "HTTP 404" not in str(exc):
			raise
		notes = "\n".join(added).strip() + f"\n\nPull request: {pr['url']}\n"
		gh(
			root,
			"release",
			"create",
			tag,
			"--target",
			sha,
			"--prerelease",
			"--latest=false",
			"--title",
			tag,
			"--notes",
			notes,
			"--repo",
			repository,
		)
		release = api(root, repository, f"/releases/tags/{tag}")
	if (
		not release.get("prerelease")
		or release.get("draft")
		or git(root, "ls-remote", "origin", f"refs/tags/{tag}").split()[:1] != [sha]
	):
		raise ResearchError("Existing GitHub release does not match the requested pre-release")
	return {"tag": tag, "url": release["html_url"], "target": sha}


def memory_checkout(root, config, runtime):
	assert_remote(root, config)
	branch = config["memory_branch"]
	if branch != "autoresearch-memory":
		raise ResearchError("Unexpected memory branch")
	path = runtime / "memory"
	ref = f"refs/heads/{branch}"
	listing = git(root, "ls-remote", "origin", ref)
	if listing:
		git(root, "fetch", "--no-tags", "origin", f"{ref}:refs/remotes/origin/{branch}")
		source = f"refs/remotes/origin/{branch}"
	else:
		source = base_commit(root)
		if not git(root, "ls-tree", source, "--", "autoresearch/config.json"):
			raise ResearchError(
				"Merge the reviewed research infrastructure before initializing remote memory"
			)
	if path.exists():
		if git(path, "status", "--porcelain"):
			raise ResearchError("Publish or inspect local memory changes before syncing")
		git(path, "merge", "--ff-only", source)
	else:
		git(root, "worktree", "add", "--detach", str(path), source)
	return path / "autoresearch" / "research"


def require_reservation(root, config, record):
	if record["local"]:
		return
	assert_remote(root, config)
	branch = config["memory_branch"]
	if branch != "autoresearch-memory":
		raise ResearchError("Unexpected memory branch")
	ref = f"refs/remotes/origin/{branch}"
	git(root, "fetch", "--no-tags", "origin", f"refs/heads/{branch}:{ref}")
	location = f"{ref}:autoresearch/research/experiments/{record['id']}.json"
	raw = git(root, "show", location, check=False)
	if not raw:
		raise ResearchError("Publish the experiment reservation before preparing or measuring")
	published = json.loads(raw)
	if any(published[key] != record[key] for key in ("plan", "base", "policy")):
		raise ResearchError("Published reservation differs from the frozen experiment")
	if published["stage"] in {"accepted", "rejected", "blocked"}:
		raise ResearchError("The published experiment already has a final decision")


def memory_publish(root, config, history):
	assert_remote(root, config)
	branch = config["memory_branch"]
	path = history.runtime / "memory"
	if branch != "autoresearch-memory" or history.root != path / "autoresearch" / "research":
		raise ResearchError("Use the dedicated memory checkout for publication")
	if git(path, "branch", "--show-current"):
		raise ResearchError("Memory must be a detached worktree")
	git(path, "add", "--", "autoresearch/research")
	changed = git(path, "diff", "--cached", "--name-only")
	if any(not name.startswith("autoresearch/research/") for name in changed.splitlines()):
		raise ResearchError("Only research memory may be published")
	if changed:
		git(
			path,
			"-c",
			"user.name=Codex",
			"-c",
			"user.email=codex@openai.com",
			"commit",
			"-m",
			"chore(research): record BenchPress research evidence",
		)
	git(path, "push", "origin", f"HEAD:refs/heads/{branch}")
	return git(path, "rev-parse", "HEAD")
