import hashlib
import json
import math
import os
import re
import shutil
import signal
import statistics
import subprocess
import sys
import tempfile
from pathlib import Path, PurePosixPath
from urllib.parse import urlsplit

from .git_manager import git, safe_environment
from .history import ResearchError, read

TOOL_ROOT = Path(__file__).resolve().parents[1]
TEXT_ID = re.compile(r"[a-z0-9][a-z0-9-]{2,60}")
LOCAL = {"localhost", "127.0.0.1", "::1"}
FROZEN_TEST = {"kind": "check", "budget": 90}


def evidence_text(value):
	return isinstance(value, str) and bool(value.strip()) and len(value) <= 4000


def number(value, low, high):
	return type(value) in (int, float) and low <= value <= high


def valid_scope(path):
	return (
		isinstance(path, str)
		and bool(path.strip("/"))
		and not PurePosixPath(path).is_absolute()
		and all(part not in {"", ".", ".."} for part in path.rstrip("/").split("/"))
		and not any(character in path for character in "\\\r\n\0")
	)


def plan_errors(plan, config, contract):
	if not isinstance(plan, dict):
		return ["Plan must be a JSON object"]
	required = (
		"opportunity",
		"objective",
		"hypothesis",
		"why",
		"category",
		"risk",
		"primary",
		"mode",
		"cache",
	)
	errors = [f"Missing or invalid {name}" for name in required if not evidence_text(plan.get(name))]
	if errors:
		return errors
	if not TEXT_ID.fullmatch(plan["opportunity"]):
		errors.append("Invalid opportunity ID")
	if plan["category"] not in {"performance", "reliability", "product", "quality", "security"}:
		errors.append("Unknown category")
	if plan["risk"] not in {"low", "medium", "high"}:
		errors.append("Risk must be low, medium or high")
	scopes = plan.get("scope")
	if not isinstance(scopes, list) or not scopes or not all(valid_scope(path) for path in scopes):
		errors.append("A nonempty repository-relative scope is required")
	checks = plan.get("checks")
	if not isinstance(checks, list) or not checks or not all(isinstance(key, str) for key in checks):
		return [*errors, "Plan needs a list of check IDs"]
	registered = config["checks"] | ({"contract": FROZEN_TEST} if contract else {})
	if len(set(checks)) != len(checks) or set(checks) - registered.keys() or plan["primary"] not in checks:
		return [*errors, "Checks must be registered, unique, and include the primary"]
	mode = plan["mode"]
	metrics = {key for key in checks if registered[key]["kind"] == "metric"}
	if mode == "performance":
		if plan["primary"] not in metrics or len(checks) == len(metrics):
			errors.append("Performance plans need a metric and a functional guardrail")
		if not number(plan.get("min_improvement_pct"), 0.1, 99):
			errors.append("Set a minimum improvement percentage between 0.1 and 99")
	elif mode == "functional":
		if plan["primary"] != "contract" or not contract:
			errors.append("Functional plans require a frozen assertion contract")
	else:
		errors.append("Unknown experiment mode")
	for gate in ("visual", "architecture", "user_docs", "release"):
		if type(plan.get(gate)) is not bool:
			errors.append(f"Set {gate} to true or false")
	guardrails = plan.get("max_regression_pct", {})
	if (
		not isinstance(guardrails, dict)
		or set(guardrails) != metrics - {plan["primary"]}
		or not all(number(value, 0, 99) for value in guardrails.values())
	):
		errors.append("Specify a maximum regression percentage for each secondary metric")
	if sum(registered[key]["budget"] for key in checks) > 1100:
		errors.append("The checks exceed the per-phase time budget")
	return errors


def policy_digest(config):
	digest = hashlib.sha256(json.dumps(config, sort_keys=True).encode())
	files = [*TOOL_ROOT.glob("engine/*.py"), *TOOL_ROOT.glob("benchmarks/*.py")]
	for path in sorted(files):
		digest.update(path.name.encode())
		digest.update(path.read_bytes())
	return digest.hexdigest()


def suite_path(record, role, checkout):
	value = os.environ.get(f"BP_AR_{role.upper()}_BENCH")
	if not value:
		raise ResearchError(f"Set BP_AR_{role.upper()}_BENCH to the isolated benchmark bench")
	bench = Path(value).resolve(strict=True)
	if (bench / "apps" / "benchpress").resolve() != checkout.resolve():
		raise ResearchError("Bench apps/benchpress must point to this measured worktree")
	return bench


def frappe_context(record, role, checkout):
	bench = suite_path(record, role, checkout)
	settings = read(bench / "sites" / "common_site_config.json")
	site = os.environ.get(f"BP_AR_{role.upper()}_SITE", "")
	if not re.fullmatch(r"bp_ar_[a-z0-9_]+", site):
		raise ResearchError("Use an isolated bp_ar_* test site")
	settings.update(read(bench / "sites" / site / "site_config.json"))
	if not str(settings.get("db_name", "")).startswith("bp_ar_"):
		raise ResearchError("Use an isolated bp_ar_* test database")
	if settings.get("db_host", "localhost") not in LOCAL or not settings.get("allow_tests"):
		raise ResearchError("Frappe tests require a local database and allow_tests")
	for service in ("redis_cache", "redis_queue", "redis_socketio"):
		if settings.get(service) and urlsplit(settings[service]).hostname not in LOCAL:
			raise ResearchError("Frappe tests require local Redis services")
	identity = {
		"db": [settings.get("db_port", 3306), settings["db_name"]],
		"database_type": settings.get("db_type", "mariadb"),
		"frappe": pinned_app(bench, "frappe"),
		"vpn_management": pinned_app(bench, "vpn_management"),
	}
	return bench, site, identity


def pinned_app(bench, name):
	path = bench / "apps" / name
	if not path.exists() or git(path, "status", "--porcelain", "--untracked-files=no"):
		raise ResearchError(f"{name} must be present at a clean pinned revision")
	return git(path, "rev-parse", "HEAD")


def get_command(key, spec, record, role, checkout, state):
	python = os.environ.get("BP_AR_PYTHON", sys.executable)
	if spec.get("harness"):
		script = TOOL_ROOT / "benchmarks" / spec["harness"]
		return [python, str(script), str(checkout), spec["kind"]], checkout, {}
	if key == "contract":
		script = state / "contracts" / f"{record['id']}.py.txt"
		if hashlib.sha256(script.read_bytes()).hexdigest() != record["contract_sha256"]:
			raise ResearchError("Frozen contract changed")
		return [python, str(script), str(checkout)], checkout, {}
	if key == "frappe":
		bench, site, identity = frappe_context(record, role, checkout)
		if role == "candidate":
			old = record.get("baseline", {}).get("frappe", {}).get("context", {})
			if old and (
				old["db"] == identity["db"]
				or any(old[name] != identity[name] for name in ("database_type", "frappe", "vpn_management"))
			):
				raise ResearchError("Candidate needs a separate database and equivalent app revisions")
		return ["bench", "--site", site, "run-tests", "--app", "benchpress"], bench, identity
	if key == "frontend":
		return ["yarn", "test:run"], checkout / "frontend", {}
	if key == "docs":
		return ["npm", "run", "docs:lint"], checkout, {}
	raise ResearchError(f"Unknown check {key}")


def summary(samples):
	if (
		not isinstance(samples, list)
		or len(samples) < 5
		or not all(number(value, 0.000001, 3_600_000) for value in samples)
	):
		raise ValueError("Need at least five finite, positive measurements")
	ordered = sorted(samples)
	median = statistics.median(samples)
	return {
		"median": median,
		"p95": ordered[math.ceil(0.95 * len(ordered)) - 1],
		"mad_pct": 100 * statistics.median(abs(item - median) for item in ordered) / median,
		"samples": samples,
	}


def execute(argv, cwd, budget, root):
	with tempfile.TemporaryDirectory(prefix="check-", dir=root) as folder:
		scratch = Path(folder)
		spool = scratch / "output.log"
		env = safe_environment() | {
			"PYTHONDONTWRITEBYTECODE": "1",
			"XDG_CACHE_HOME": folder,
			"XDG_CONFIG_HOME": folder,
		}
		if not shutil.which(argv[0], path=env.get("PATH")):
			return {"status": "blocked", "reason": "Required executable missing"}
		with spool.open("wb") as output:
			with subprocess.Popen(
				argv,
				cwd=cwd,
				env=env,
				stdout=output,
				stderr=subprocess.STDOUT,
				start_new_session=True,
			) as proc:
				try:
					code = proc.wait(timeout=budget)
				except subprocess.TimeoutExpired:
					os.killpg(proc.pid, signal.SIGKILL)
					proc.wait()
					return {"status": "blocked", "reason": "Check exceeded its time budget"}
		with spool.open("rb") as output:
			output.seek(max(0, spool.stat().st_size - 131072))
			tail = output.read().decode(errors="replace")
	return {"code": code, "tail": tail}


def measure(config, record, role, checkout, state, runtime):
	results = {}
	for key in record["plan"]["checks"]:
		spec = FROZEN_TEST if key == "contract" else config["checks"][key]
		try:
			argv, cwd, context = get_command(key, spec, record, role, checkout, state)
			raw = execute(argv, cwd, spec["budget"], runtime)
		except (ResearchError, OSError, ValueError, KeyError, TypeError) as exc:
			results[key] = {"status": "blocked", "reason": str(exc)[:350]}
			continue
		entry = {"command": [Path(argv[0]).name, *argv[1:]], "context": context}
		if "status" in raw:
			results[key] = entry | raw
			continue
		code, tail = raw["code"], raw["tail"]
		entry |= {"exit_code": code, "status": "pass" if code == 0 else "fail"}
		if code and (
			code in (126, 127)
			or re.search(r"ModuleNotFoundError|ImportError:|ConnectionRefusedError|command not found", tail)
		):
			entry |= {"status": "blocked", "reason": "Runtime dependency or service unavailable"}
		if key == "contract" and code:
			entry["status"] = (
				"assertion" if code == 3 and "BP_AR_ASSERTION_FAILED" in tail.splitlines() else "blocked"
			)
		if key == "frappe":
			counts = re.findall(r"(?m)^Ran ([1-9][0-9]*) tests? in ", tail)
			if counts:
				entry["test_cases_reported"] = sum(int(count) for count in counts)
			if re.search(r"(?m)^FAILED(?:\s|$)", tail):
				entry |= {"status": "fail", "reason": "Frappe reported failing tests"}
			elif code == 0 and not counts:
				entry |= {"status": "blocked", "reason": "Frappe did not report executed tests"}
		if spec["kind"] == "metric" and code == 0:
			try:
				line = next(line for line in reversed(tail.splitlines()) if line.startswith("BP_AR_METRIC "))
				entry |= summary(json.loads(line.removeprefix("BP_AR_METRIC ")))
				entry["unit"] = spec["unit"]
			except (StopIteration, ValueError):
				entry |= {"status": "blocked", "reason": "Benchmark emitted invalid measurements"}
		results[key] = entry
	return results


def compare(record):
	plan = record["plan"]
	primary = plan["primary"]
	baseline = record["baseline"]
	candidate = record["candidate"]
	for key in plan["checks"]:
		expected = "assertion" if key == primary and plan["mode"] == "functional" else "pass"
		if baseline[key]["status"] != expected:
			return "blocked", f"Baseline {key} returned {baseline[key]['status']}; expected {expected}"
		status = candidate[key]["status"]
		if status != "pass":
			return ("blocked" if status == "blocked" else "rejected"), f"Candidate {key} returned {status}"
	if plan["mode"] == "performance":
		before, after = baseline[primary], candidate[primary]
		gain = 100 * (1 - after["median"] / before["median"])
		noise = 2 * max(before["mad_pct"], after["mad_pct"])
		if gain <= noise or gain < plan["min_improvement_pct"]:
			return (
				"rejected",
				f"Improvement {gain:.2f}% did not exceed threshold and the {noise:.2f}% noise band",
			)
	for key, budget in plan.get("max_regression_pct", {}).items():
		before, after = baseline[key], candidate[key]
		if 100 * (after["median"] / before["median"] - 1) > budget:
			return "rejected", f"{key} exceeded its {budget}% regression budget"
	return "validated", "Frozen evaluation passed"
