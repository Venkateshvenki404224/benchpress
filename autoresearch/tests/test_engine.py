import copy
import csv
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from autoresearch.engine import experiment, reporting, shipping
from autoresearch.engine.evaluation import compare, execute, plan_errors, summary
from autoresearch.engine.git_manager import candidate_diff, git, scope_violation
from autoresearch.engine.history import History, ResearchError, save

ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / "config.json").read_text())
PLAN = {
	"opportunity": "functional-contract",
	"objective": "Correct the value",
	"hypothesis": "The reported value becomes correct",
	"why": "The stored value is wrong",
	"category": "quality",
	"risk": "low",
	"primary": "contract",
	"mode": "functional",
	"cache": "No caches used",
	"scope": ["value.txt", "CHANGELOG.md"],
	"checks": ["contract"],
	"visual": False,
	"architecture": False,
	"user_docs": False,
	"release": False,
}


class ExperimentTests(unittest.TestCase):
	def setUp(self):
		cleanup = tempfile.TemporaryDirectory()
		self.addCleanup(cleanup.cleanup)
		self.root = Path(cleanup.name)
		self.repo = self.root / "source"
		self.repo.mkdir()
		git(self.repo, "init", "-b", "version-16-codex")
		git(self.repo, "config", "user.email", "test@example.com")
		git(self.repo, "config", "user.name", "Test User")
		(self.repo / "value.txt").write_text("bad")
		(self.repo / "CHANGELOG.md").write_text("## Unreleased\n")
		git(self.repo, "add", ".")
		git(self.repo, "commit", "-m", "fixture")
		self.history = History(self.root / "research", self.root / "runtime")
		save(
			self.history.root / "backlog.json",
			[PLAN | {"id": PLAN["opportunity"], "title": "Functional contract", "status": "ready"}],
		)
		self.contract = self.root / "contract.py"
		self.contract.write_text(
			"import pathlib, sys\n"
			"if (pathlib.Path(sys.argv[1]) / 'value.txt').read_text() != 'good':\n"
			"    print('BP_AR_ASSERTION_FAILED')\n"
			"    sys.exit(3)\n"
		)

	def begin(self):
		return experiment.start(self.repo, self.history, CONFIG, PLAN, self.contract, True)

	def measured(self, value="good"):
		item = self.begin()
		identifier = item["id"]
		baseline = experiment.measure_phase(self.repo, self.history, CONFIG, identifier, "baseline")
		self.assertEqual(baseline["stage"], "baselined")
		self.assertEqual(baseline["baseline"]["contract"]["status"], "assertion")
		candidate = experiment.worktree(self.repo, self.history, identifier)
		(candidate / "value.txt").write_text(value)
		(candidate / "CHANGELOG.md").write_text("## Unreleased\n\n- Correct the value.\n")
		git(candidate, "add", "value.txt", "CHANGELOG.md")
		git(candidate, "commit", "-m", "fix(test): correct the value")
		return experiment.measure_phase(self.repo, self.history, CONFIG, identifier, "candidate")

	def test_acceptance_and_reconciliation_after_interruption(self):
		item = self.measured()
		review = {
			"sha": item["candidate_sha"],
			"verdict": "APPROVE",
			"summary": "Verified",
			"lesson": "Use a contract",
		}
		item = experiment.decision(self.repo, self.history, CONFIG, item["id"], review)
		self.assertEqual(item["stage"], "accepted")
		self.assertEqual(item["shipping"]["status"], "local")
		old = self.history.ledger.read_bytes()
		resumed = History(self.history.root, self.history.runtime)
		with resumed.lock():
			self.assertEqual(resumed.record(item["id"])["candidate_sha"], item["candidate_sha"])
		self.assertEqual(old, resumed.ledger.read_bytes())
		resumed.ledger.unlink()
		with resumed.lock():
			with resumed.ledger.open() as file:
				rows = list(csv.DictReader(file, delimiter="\t"))
			self.assertEqual([row["decision"] for row in rows], ["accepted"])
		experiment.close_worktrees(self.repo, resumed, item)
		self.assertEqual(len(resumed.records()), 1)

	def test_rejecting_candidate_preserves_base_and_candidate(self):
		item = self.measured(value="still bad")
		self.assertEqual(item["stage"], "rejected")
		self.assertEqual(item["candidate"]["contract"]["status"], "assertion")
		self.assertEqual(git(self.repo, "show", f"{item['base']}:value.txt"), "bad")
		self.assertIn("rejected", self.history.ledger.read_text())

	def test_missing_dependency_blocks_baseline(self):
		self.contract.write_text("import non_existing_benchpress_fixture_dependency\n")
		item = self.begin()
		item = experiment.measure_phase(self.repo, self.history, CONFIG, item["id"], "baseline")
		self.assertEqual(item["stage"], "blocked")
		self.assertEqual(item["baseline"]["contract"]["status"], "blocked")

	def test_active_experiment_and_daily_limit(self):
		item = self.begin()
		with self.assertRaisesRegex(ResearchError, "active experiment"):
			self.begin()
		experiment.finish(self.history, CONFIG, item, "blocked", "test fixture", "test fixture")
		with self.assertRaisesRegex(ResearchError, "this date"):
			self.begin()

	def test_old_hypothesis_needs_new_evidence(self):
		item = self.begin()
		item["timestamp"] = "2020-01-01T09:00:00+05:30"
		experiment.finish(self.history, CONFIG, item, "rejected", "test fixture", "test fixture")
		with self.assertRaisesRegex(ResearchError, "new evidence"):
			self.begin()

	def test_policy_change_blocks_run(self):
		item = self.begin()
		modified = copy.deepcopy(CONFIG)
		modified["checks"]["deploy-log"]["budget"] += 1
		with self.assertRaisesRegex(ResearchError, "evaluator changed"):
			experiment.measure_phase(self.repo, self.history, modified, item["id"], "baseline")

	def test_frozen_contract_digest_blocks_tampering(self):
		item = self.begin()
		(self.history.root / "contracts" / f"{item['id']}.py.txt").write_text("print('modified')\n")
		item = experiment.measure_phase(self.repo, self.history, CONFIG, item["id"], "baseline")
		self.assertEqual(item["stage"], "blocked")
		self.assertIn("changed", item["baseline"]["contract"]["reason"])

	def test_diff_represents_multiple_files_with_the_same_status(self):
		item = self.measured()
		diff = candidate_diff(self.repo, item["base"], item["candidate_sha"])
		self.assertEqual(diff, {"CHANGELOG.md": "M", "value.txt": "M"})

	def test_reviewer_rejection_keeps_evidence(self):
		item = self.measured()
		review = {
			"sha": item["candidate_sha"],
			"verdict": "REQUEST CHANGES",
			"summary": "Regression",
			"lesson": "Improve guardrail",
		}
		outcome = experiment.decision(self.repo, self.history, CONFIG, item["id"], review)
		self.assertEqual(outcome["stage"], "rejected")
		self.assertEqual(outcome["review"]["verdict"], "REQUEST CHANGES")

	def test_visual_approval_requires_screenshots(self):
		item = self.measured()
		item["plan"]["visual"] = True
		review = {
			"sha": item["candidate_sha"],
			"verdict": "APPROVE",
			"summary": "Measured",
			"lesson": "Keep screenshots",
		}
		with self.assertRaisesRegex(ResearchError, "screenshots"):
			experiment.validate_review(self.repo, item, review)

	def test_dashboard_escapes_research_text(self):
		item = self.begin()
		item["plan"]["hypothesis"] = "<script>alert(1)</script>"
		self.history.update(item)
		output = reporting.dashboard(self.history, self.root / "dashboard.html")
		self.assertIn("&lt;script&gt;", output.read_text())
		self.assertNotIn("<script>", output.read_text())


class EvaluationTests(unittest.TestCase):
	def test_benefit_below_noise_rejects(self):
		before = {"status": "pass", "median": 100, "mad_pct": 5}
		after = {"status": "pass", "median": 93, "mad_pct": 2}
		record = {
			"plan": {
				"mode": "performance",
				"primary": "deploy-log",
				"checks": ["deploy-log"],
				"min_improvement_pct": 4,
			},
			"baseline": {"deploy-log": before},
			"candidate": {"deploy-log": after},
		}
		self.assertEqual(compare(record)[0], "rejected")

	def test_secondary_metric_regression_rejects(self):
		record = {
			"plan": PLAN
			| {
				"mode": "performance",
				"primary": "speed",
				"checks": ["speed", "guard"],
				"min_improvement_pct": 10,
				"max_regression_pct": {"guard": 5},
			},
			"baseline": {
				"speed": {"status": "pass", "median": 100, "mad_pct": 0},
				"guard": {"status": "pass", "median": 100},
			},
			"candidate": {
				"speed": {"status": "pass", "median": 50, "mad_pct": 0},
				"guard": {"status": "pass", "median": 110},
			},
		}
		self.assertEqual(compare(record), ("rejected", "guard exceeded its 5% regression budget"))

	def test_missing_executable_and_timeout_block(self):
		with tempfile.TemporaryDirectory() as folder:
			missing = execute(["bp-ar-fixture-missing"], folder, 1, folder)
			timeout = execute(["sleep", "2"], folder, 0.05, folder)
		self.assertEqual(missing["status"], "blocked")
		self.assertIn("budget", timeout["reason"])

	def test_invalid_metric_and_plan(self):
		with self.assertRaises(ValueError):
			summary([1, 2, 3, 4, float("nan")])
		self.assertTrue(plan_errors(PLAN | {"scope": ["../file"]}, CONFIG, True))
		self.assertTrue(plan_errors(PLAN | {"checks": ["contract", "unknown"]}, CONFIG, True))

	def test_existing_tests_and_policy_are_protected(self):
		self.assertTrue(scope_violation({"benchpress/tests/test_demo.py": "M"}, ["benchpress/"]))
		self.assertTrue(scope_violation({".github/workflows/ci.yml": "M"}, [".github/"]))
		self.assertFalse(scope_violation({"benchpress/tests/test_regression.py": "A"}, ["benchpress/"]))


class ShippingTests(unittest.TestCase):
	def test_wrong_target_cannot_merge_or_release(self):
		record = {
			"id": "trial",
			"candidate_sha": "abc",
			"stage": "accepted",
			"local": False,
			"plan": {"release": True, "risk": "low", "category": "quality"},
		}
		pr = {"baseRefName": "version-16", "headRefName": "experiment/trial", "headRefOid": "abc"}
		with patch.object(shipping, "assert_remote"):
			with self.assertRaises(ResearchError):
				shipping.merge(ROOT, CONFIG, record, pr)
			with self.assertRaises(ResearchError):
				shipping.publish_release(ROOT, CONFIG, record, pr)

	def test_unprotected_branch_blocks_merge(self):
		with patch.object(shipping, "api", return_value={"protected": False}):
			with self.assertRaisesRegex(ResearchError, "protection is disabled"):
				shipping.verify_protection(ROOT, CONFIG)

	def test_self_review_is_not_independent(self):
		pr = {
			"author": {"login": "codex"},
			"reviewDecision": "APPROVED",
			"headRefOid": "abc",
			"reviews": [
				{
					"author": {"login": "codex"},
					"state": "APPROVED",
					"commit": {"oid": "abc"},
					"authorAssociation": "OWNER",
				},
			],
		}
		self.assertFalse(shipping.independent_review(pr, "codex"))
		pr["reviews"][0]["author"]["login"] = "reviewer"
		self.assertTrue(shipping.independent_review(pr, "codex"))
		pr["reviews"][0]["commit"]["oid"] = "stale"
		self.assertFalse(shipping.independent_review(pr, "codex"))

	def test_no_release_trigger_reenters_research(self):
		workflow = (ROOT.parent / ".github/workflows/autoresearch.yml").read_text()
		self.assertNotIn("release:", workflow)
		self.assertNotIn("schedule:", workflow)

	def test_memory_uses_git_non_fast_forward_guard(self):
		with tempfile.TemporaryDirectory() as temporary:
			root = Path(temporary)
			remote = root / "remote"
			first = root / "first"
			second = root / "second"
			git(root, "init", "--bare", str(remote))
			git(root, "clone", str(remote), str(first))
			for local in (first,):
				git(local, "config", "user.email", "test@example.com")
				git(local, "config", "user.name", "Test User")
			git(first, "commit", "--allow-empty", "-m", "memory base")
			git(first, "push", "origin", "HEAD:autoresearch-memory")
			git(root, "clone", "-b", "autoresearch-memory", str(remote), str(second))
			git(second, "config", "user.email", "test@example.com")
			git(second, "config", "user.name", "Test User")
			git(first, "commit", "--allow-empty", "-m", "first reservation")
			git(second, "commit", "--allow-empty", "-m", "second reservation")
			git(first, "push", "origin", "HEAD:autoresearch-memory")
			with self.assertRaisesRegex(ResearchError, "non-fast-forward|fetch first"):
				git(second, "push", "origin", "HEAD:autoresearch-memory")


if __name__ == "__main__":
	unittest.main()
