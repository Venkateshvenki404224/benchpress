import json

from .evaluation import TEXT_ID, evidence_text, number, valid_scope
from .git_manager import git
from .history import ResearchError, save
from .shipping import gh

SCORES = ("impact", "benefit", "reliability", "confidence", "evaluation", "effort")
RISKS = {"low": 0, "medium": 4, "high": 10}


def add(history, opportunity):
	fields = (
		"id",
		"title",
		"problem",
		"category",
		"evidence",
		"benefit_detail",
		"hypothesis",
		"evaluation_method",
	)
	if not isinstance(opportunity, dict) or any(not evidence_text(opportunity.get(key)) for key in fields):
		raise ResearchError("Opportunity is missing required research fields")
	if not TEXT_ID.fullmatch(opportunity["id"]):
		raise ResearchError("Invalid opportunity ID")
	if opportunity.get("risk") not in RISKS or any(not number(opportunity.get(key), 0, 5) for key in SCORES):
		raise ResearchError("Set risk and prioritization scores from 0 through 5")
	if opportunity["category"] not in {"performance", "reliability", "product", "quality", "security"}:
		raise ResearchError("Unknown opportunity category")
	files = opportunity.get("files")
	dependencies = opportunity.get("dependencies")
	if not isinstance(files, list) or not files or not all(valid_scope(path) for path in files):
		raise ResearchError("Opportunity must identify repository source files")
	if not isinstance(dependencies, list) or not all(evidence_text(value) for value in dependencies):
		raise ResearchError("List opportunity dependencies")
	if opportunity.get("status") not in {"ready", "deferred", "closed"}:
		raise ResearchError("Opportunity status must be ready, deferred or closed")
	items = {item["id"]: item for item in history.backlog()}
	items[opportunity["id"]] = opportunity
	save(history.root / "backlog.json", sorted(items.values(), key=lambda row: row["id"]))
	return opportunity


def score(item):
	return sum(item[key] for key in SCORES if key != "effort") - item["effort"] - RISKS[item["risk"]]


def discover(root, config, history, online):
	attempts = history.records()
	items = []
	for item in history.backlog():
		previous = [
			{"id": record["id"], "decision": record["stage"], "lesson": record.get("lesson")}
			for record in attempts
			if record["plan"]["opportunity"] == item["id"]
		]
		items.append(
			item
			| {
				"score": score(item),
				"previous_experiments": previous,
				"selectable": item["status"] == "ready" and item["category"] != "security" and not previous,
			}
		)
	info = {
		"backlog": sorted(items, key=lambda item: (-item["score"], item["id"])),
		"recent_commits": git(root, "log", "-12", "--format=%h %s").splitlines(),
	}
	if online:
		repository = config["repository"]
		for resource, args in {
			"issues": ["issue", "list", "--limit", "20", "--json", "title,number,url,labels,updatedAt"],
			"open_autonomous_prs": [
				"pr",
				"list",
				"--base",
				config["branch"],
				"--state",
				"open",
				"--limit",
				"30",
				"--json",
				"number,url,title,headRefName,mergeStateStatus",
			],
		}.items():
			info[resource] = json.loads(gh(root, *args, "--repo", repository))
	return info
