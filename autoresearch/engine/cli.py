import argparse
import json
import sys
from pathlib import Path

from . import discovery, experiment, reporting, shipping
from .git_manager import base_commit, checkout, git
from .history import FINAL, History, ResearchError, now, read


def parser():
	cli = argparse.ArgumentParser(prog="python -m autoresearch")
	cli.add_argument("--runtime", type=Path)
	cli.add_argument("--state", type=Path, help="Research directory for local pilot use")
	commands = cli.add_subparsers(dest="command", required=True)
	discover = commands.add_parser("discover")
	discover.add_argument("--online", action="store_true")
	commands.add_parser("status")
	commands.add_parser("memory-sync")
	commands.add_parser("memory-publish")
	opportunity = commands.add_parser("opportunity")
	opportunity.add_argument("file", type=Path)
	begin = commands.add_parser("start")
	begin.add_argument("plan", type=Path)
	begin.add_argument("--contract", type=Path)
	begin.add_argument("--local-base", action="store_true")
	for name in (
		"prepare",
		"baseline",
		"candidate",
		"decide",
		"block",
		"cleanup",
		"publish",
		"pr-status",
		"merge",
		"release",
	):
		sub = commands.add_parser(name)
		sub.add_argument("id")
		if name == "prepare":
			sub.add_argument("--baseline", action="store_true")
		if name == "decide":
			sub.add_argument("review", type=Path)
		if name == "block":
			sub.add_argument("reason")
			sub.add_argument("lesson")
		if name == "publish":
			sub.add_argument("description", type=Path)
	report = commands.add_parser("report")
	report.add_argument("--note")
	dashboard = commands.add_parser("dashboard")
	dashboard.add_argument("output", type=Path, nargs="?", default=Path("autoresearch/dashboard.html"))
	return cli


def dispatch(args, root, history, config):
	command = args.command
	if command == "status":
		return history.records()
	if command == "discover":
		return discovery.discover(root, config, history, args.online)
	if command == "opportunity":
		return discovery.add(history, read(args.file))
	if command == "memory-sync":
		return str(shipping.memory_checkout(root, config, history.runtime))
	if command == "memory-publish":
		return shipping.memory_publish(root, config, history)
	if command == "report":
		return str(reporting.report(config, history, args.note))
	if command == "dashboard":
		return str(reporting.dashboard(history, args.output))
	if command == "start":
		if not args.local_base:
			shipping.assert_remote(root, config)
			expected = history.runtime / "memory" / "autoresearch" / "research"
			if history.root != expected:
				raise ResearchError("Synchronize the remote research memory before a live experiment")
			base = base_commit(root)
			if git(
				root,
				"diff",
				"--name-only",
				base,
				"--",
				"autoresearch/config.json",
				"autoresearch/engine",
				"autoresearch/benchmarks",
			):
				raise ResearchError("Use the protected controller from the latest autonomous branch")
			discovered = discovery.discover(root, config, history, True)
			if discovered["open_autonomous_prs"]:
				raise ResearchError("Resolve the open autonomous pull request before starting")
		return experiment.start(root, history, config, read(args.plan), args.contract, args.local_base)
	if command == "prepare":
		item = history.record(args.id)
		shipping.require_reservation(root, config, item)
		if args.baseline:
			if item["stage"] != "planned":
				raise ResearchError("Baseline preparation requires a planned experiment")
			return str(checkout(root, item, history.runtime, "baseline"))
		return str(experiment.worktree(root, history, args.id))
	if command in {"baseline", "candidate"}:
		shipping.require_reservation(root, config, history.record(args.id))
		return experiment.measure_phase(root, history, config, args.id, command)
	if command == "decide":
		return experiment.decision(root, history, config, args.id, read(args.review))
	record = history.record(args.id)
	if command == "block":
		if record["stage"] in FINAL:
			raise ResearchError("The experiment already has a final decision")
		return experiment.finish(history, config, record, "blocked", args.reason, args.lesson)
	if command == "cleanup":
		experiment.close_worktrees(root, history, record)
		return record["id"]
	if command == "publish":
		detail = read(args.description)
		record["shipping"] = shipping.publish(root, config, record, detail["title"], detail["points"])
	else:
		number = record.get("shipping", {}).get("number")
		if not number:
			raise ResearchError("Experiment has no linked GitHub pull request")
		pr = shipping.pull(root, config, number)
		if not shipping.matching_pull(record, pr):
			raise ResearchError("GitHub's head or base differs from the published experiment")
		if command == "pr-status":
			record["shipping"] = shipping.shipping(pr)
		elif command == "merge":
			record["shipping"] = shipping.merge(root, config, record, pr)
		elif command == "release":
			record["release"] = shipping.publish_release(root, config, record, pr)
	record["shipping_updated_at"] = now(config)
	history.update(record)
	return record


def main():
	args = parser().parse_args()
	try:
		root = Path(git(Path.cwd(), "rev-parse", "--show-toplevel"))
		config = read(root / "autoresearch" / "config.json")
		runtime = (args.runtime or root.parent / ".benchpress-autoresearch-runtime").resolve()
		memory = runtime / "memory" / "autoresearch" / "research"
		state = (
			args.state
			or (
				memory
				if memory.exists() and args.command != "memory-sync"
				else root / "autoresearch" / "research"
			)
		).resolve()
		if args.command == "memory-sync":
			state = root / "autoresearch" / "research"
		history = History(state, runtime)
		with history.lock():
			result = dispatch(args, root, history, config)
		print(json.dumps(result, indent=2, ensure_ascii=False))
		return 0
	except (ResearchError, KeyError, OSError, ValueError) as exc:
		print(f"AutoResearch: {exc}", file=sys.stderr)
		return 1
