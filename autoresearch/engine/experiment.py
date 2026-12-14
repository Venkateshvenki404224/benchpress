import hashlib
import re
from pathlib import Path

from .evaluation import compare, evidence_text, measure, plan_errors, policy_digest
from .git_manager import base_commit, candidate_diff, checkout, clean, git, scope_violation
from .history import FINAL, ResearchError, now, write


def start(root, history, config, plan, contract, local):
	source = Path(contract).read_text() if contract else ""
	errors = plan_errors(plan, config, bool(source))
	if errors:
		raise ResearchError("; ".join(errors))
	records = history.records()
	timestamp = now(config)
	opportunity = next((item for item in history.backlog() if item["id"] == plan["opportunity"]), None)
	if not opportunity:
		raise ResearchError("Research opportunity must be recorded in the backlog")
	if opportunity.get("risk") != plan["risk"] or opportunity.get("category") != plan["category"]:
		raise ResearchError("Plan risk and category must match the backlog")
	if opportunity.get("status") != "ready" or plan["category"] == "security":
		raise ResearchError("Choose a ready opportunity for the daily engineering workflow")
	if any(item["stage"] not in FINAL for item in records):
		raise ResearchError("Resume or close the active experiment first")
	if any(
		item["stage"] == "accepted"
		and item.get("shipping", {}).get("status") not in {"merged", "closed", "local"}
		for item in records
	):
		raise ResearchError("Resolve the previous accepted experiment before starting another")
	if sum(item["timestamp"][:10] == timestamp[:10] for item in records) >= config["max_experiments_per_day"]:
		raise ResearchError("The session already has an experiment for this date")
	for item in records:
		old = item["plan"]
		related = old["opportunity"] == plan["opportunity"] or normalize(old["hypothesis"]) == normalize(
			plan["hypothesis"]
		)
		evidence = plan.get("retry_evidence")
		if related and (not evidence_text(evidence) or evidence == old.get("retry_evidence")):
			raise ResearchError("Provide new evidence before revisiting this hypothesis")
	base = base_commit(root, local)
	identifier = f"{timestamp[:10]}-{plan['opportunity']}"
	if source:
		if len(source) > 64_000:
			raise ResearchError("Frozen contract exceeds 64,000 characters")
		write(history.root / "contracts" / f"{identifier}.py.txt", source)
	record = {
		"id": identifier,
		"timestamp": timestamp,
		"stage": "planned",
		"base": base,
		"plan": plan,
		"policy": policy_digest(config),
		"local": local,
		"contract_sha256": hashlib.sha256(source.encode()).hexdigest() if source else "",
	}
	history.update(record)
	return record


def normalize(value):
	return re.sub(r"\W+", " ", value.lower()).strip()


def measure_phase(root, history, config, identifier, phase):
	record = history.record(identifier)
	if record["policy"] != policy_digest(config):
		raise ResearchError("The protected evaluator changed since this plan was frozen")
	prior = {"baseline": {"planned"}, "candidate": {"baselined", "measured"}}[phase]
	if record["stage"] not in prior:
		raise ResearchError(f"Cannot collect {phase} in stage {record['stage']}")
	path = checkout(root, record, history.runtime, phase)
	clean(path)
	sha = git(path, "rev-parse", "HEAD")
	if phase == "candidate":
		diff = candidate_diff(root, record["base"], sha)
		record["candidate_sha"] = sha
		record["changed_files"] = sorted(diff)
		error = scope_violation(diff, record["plan"]["scope"]) or required_checks(record)
		if error:
			return finish(
				history, config, record, "rejected", error, "Review experiment scope before another run"
			)
	record[phase] = measure(config, record, phase, path, history.root, history.runtime)
	clean(path)
	if git(path, "rev-parse", "HEAD") != sha:
		raise ResearchError("The measured commit changed during evaluation")
	if phase == "baseline":
		for key, result in record[phase].items():
			expected = (
				"assertion"
				if key == record["plan"]["primary"] and record["plan"]["mode"] == "functional"
				else "pass"
			)
			if result["status"] != expected:
				return finish(
					history,
					config,
					record,
					"blocked",
					f"Baseline {key} returned {result['status']}; expected {expected}",
					result.get("reason", "Establish a valid baseline before changing this workflow"),
				)
		record["stage"] = "baselined"
	else:
		stage, reason = compare(record)
		if stage in FINAL:
			return finish(history, config, record, stage, reason, "See frozen measurements and check results")
		record["stage"] = "measured"
	history.update(record)
	return record


def classification(files):
	frappe = any(
		path.startswith("benchpress/") and (path.endswith((".py", ".json")) or "/doctype/" in path)
		for path in files
	)
	frontend = any(
		path.startswith(
			("frontend/", "site/", "benchpress/www/", "benchpress/public/", "benchpress/templates/")
		)
		or path.endswith((".vue", ".html", ".jinja", ".css"))
		for path in files
	)
	security = any(
		re.search(r"(^|/)(?:auth|permissions?|security|signup|oauth|vpn|captcha|payments?)(?:[./_]|$)", path)
		for path in files
	)
	return frappe, frontend, security


def required_checks(record):
	plan = record["plan"]
	frappe, frontend, security = classification(record["changed_files"])
	checks = set(plan["checks"])
	if frappe and "frappe" not in checks:
		return "A non-trivial Frappe diff requires the Frappe test gate in the frozen plan"
	if frontend and (
		not plan["visual"]
		or (
			any(path.startswith("frontend/") for path in record["changed_files"]) and "frontend" not in checks
		)
	):
		return "Rendered changes require visual review and applicable frontend checks"
	if security or plan["category"] == "security":
		return "Security-sensitive changes require an owner-led defensive engineering path"
	if any(path.startswith("docs/") for path in record["changed_files"]) and "docs" not in checks:
		return "Documentation changes require docs lint"
	if "CHANGELOG.md" not in record["changed_files"]:
		return "Product changes must update CHANGELOG.md"
	return ""


def finish(history, config, record, stage, reason, lesson):
	record.update(stage=stage, reason=reason, lesson=lesson, decided_at=now(config))
	history.update(record)
	return record


def evidence_path(root, candidate, path, suffix, prefix):
	if not isinstance(path, str) or not path.startswith(prefix) or not path.endswith(suffix):
		return False
	kind = git(root, "ls-tree", candidate, "--", path, check=False)
	return kind.startswith(("100644 blob ", "100755 blob "))


def validate_review(root, record, review):
	if not isinstance(review, dict) or review.get("sha") != record["candidate_sha"]:
		raise ResearchError("Review must name the exact measured commit")
	for field in ("summary", "lesson"):
		if not evidence_text(review.get(field)):
			raise ResearchError(f"Review requires {field}")
	if review.get("verdict") not in {"APPROVE", "REQUEST CHANGES", "BLOCKED"}:
		raise ResearchError("Unknown review verdict")
	if review["verdict"] != "APPROVE":
		return
	frappe, frontend, _ = classification(record["changed_files"])
	if frappe and not all(
		evidence_text(review.get(key)) for key in ("implementer", "tester", "frappe_reviewer")
	):
		raise ResearchError("Frappe implementer, tester and reviewer evidence is required")
	if frontend or record["plan"]["visual"]:
		images = review.get("screenshots", [])
		if review.get("visual_verdict") != "LGTM" or not isinstance(images, list) or not images:
			raise ResearchError("Visual review and screenshots are required")
		if not all(
			evidence_path(root, review["sha"], path, ".png", "docs/implementation/media/") for path in images
		):
			raise ResearchError("Every screenshot must be a committed PNG under docs/implementation/media/")
		if len(images) < 2 and not evidence_text(review.get("new_screen")):
			raise ResearchError("Capture before and after, or explain why the screen is new")
	if record["plan"]["architecture"] and not evidence_text(review.get("owner_decision")):
		raise ResearchError("The architecture decision needs owner evidence")
	if record["plan"]["user_docs"] and not evidence_text(review.get("user_guide")):
		raise ResearchError("Operator-facing changes need a user-guide result")


def decision(root, history, config, identifier, review):
	record = history.record(identifier)
	if record["stage"] != "measured" or record["policy"] != policy_digest(config):
		raise ResearchError("Decision requires a measured candidate under the frozen policy")
	validate_review(root, record, review)
	stage = {"APPROVE": "accepted", "REQUEST CHANGES": "rejected", "BLOCKED": "blocked"}[review["verdict"]]
	record["review"] = review
	if stage == "accepted" and record["local"]:
		record["shipping"] = {"status": "local"}
	return finish(history, config, record, stage, review["summary"], review["lesson"])


def worktree(root, history, identifier):
	record = history.record(identifier)
	if record["stage"] not in {"baselined", "measured"}:
		raise ResearchError("Collect a valid baseline before preparing the candidate")
	return checkout(root, record, history.runtime, "candidate")


def close_worktrees(root, history, record):
	if record["stage"] not in FINAL:
		raise ResearchError("Cannot clean up an active experiment")
	for role in ("baseline", "candidate"):
		path = history.runtime / "worktrees" / record["id"] / role
		if path.exists():
			git(root, "worktree", "remove", str(path))
