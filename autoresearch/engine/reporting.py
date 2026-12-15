from html import escape
from pathlib import Path
from urllib.parse import urlsplit

from .history import FINAL, ResearchError, now, write


def metric_lines(record):
	rows = []
	for key in record["plan"]["checks"]:
		cells = []
		for phase in ("baseline", "candidate"):
			evidence = record.get(phase, {}).get(key, {})
			value = evidence.get("median")
			if value is None:
				cells.append(evidence.get("status", "pending"))
			else:
				cells.append(
					f"{value:.3f} {evidence['unit']} median, {evidence['p95']:.3f} p95, {evidence['mad_pct']:.1f}% MAD"
				)
		rows.append((key, *cells))
	return rows


def report(config, history, note=None):
	date = now(config)[:10]
	selected = [row for row in history.records() if row["timestamp"].startswith(date)]
	if not selected and not note:
		raise ResearchError("Record the no-change or blocked reason for a day without an experiment")
	content = [f"# Research report · {date}"]
	for row in selected:
		plan = row["plan"]
		review = row.get("review", {})
		shipping = row.get("shipping", {})
		release = row.get("release", {})
		content.extend(
			[
				f"## {row['id']}",
				plan["why"],
				f"Hypothesis — {plan['hypothesis']}",
				f"Decision — {row['stage']}. {row.get('reason', '')}",
				"| Check | Baseline | Candidate |\n|---|---|---|",
				*["| " + " | ".join(cells) + " |" for cells in metric_lines(row)],
				f"Base — `{row['base']}`",
				f"Candidate — `{row.get('candidate_sha', 'pending')}`",
				"Files — " + ", ".join(row.get("changed_files") or ["pending"]),
				f"Review — {review.get('verdict', 'pending')}. {review.get('summary', '')}",
				f"Frappe review — {review.get('frappe_reviewer', 'pending or inapplicable')}",
				f"Visual review — {review.get('visual_verdict', 'pending or inapplicable')}",
				f"Shipcraft skills — {review.get('skills', 'pending or inapplicable')}",
				f"Pull request — {shipping.get('url', 'pending')}",
				"CI — "
				+ (
					", ".join(f"{item['name']} {item['result']}" for item in shipping.get("checks", []))
					or "pending"
				),
				f"Merge — {shipping.get('status', 'pending')}",
				f"Experimental release — {release.get('url', 'pending or inapplicable')}",
				f"Lesson or blocker — {row.get('lesson', 'pending')}",
				f"Next opportunity — {review.get('next_opportunity', 'Review the ranked backlog')}",
			]
		)
	if note:
		content.append(note)
	output = history.root / "daily_reports" / f"{date}.md"
	write(output, "\n\n".join(part.rstrip() for part in content) + "\n")
	return output


def table(headers, rows):
	head = "".join(f"<th>{escape(str(cell))}</th>" for cell in headers)
	body = "".join(
		"<tr>" + "".join(f"<td>{escape(str(cell))}</td>" for cell in row) + "</tr>" for row in rows
	)
	return f'<div class="scroll"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def link(url, label):
	parsed = urlsplit(url)
	if parsed.scheme != "https" or parsed.netloc != "github.com":
		return escape(label)
	return f'<a href="{escape(url, quote=True)}">{escape(label)}</a>'


def dashboard(history, output):
	rows = history.records()
	totals = {label: sum(row["stage"] == label for row in rows) for label in FINAL}
	terminal = sum(totals.values())
	success = f"{totals['accepted'] / terminal:.0%}" if terminal else "—"
	cards = [
		("Total experiments", len(rows)),
		("Accepted", totals["accepted"]),
		("Rejected", totals["rejected"]),
		("Blocked", totals["blocked"]),
		("Acceptance rate", success),
	]
	count = "".join(f"<div><dt>{name}</dt><dd>{value}</dd></div>" for name, value in cards)
	active = next((row for row in rows if row["stage"] not in FINAL), None)
	activity = f"{active['id']} · {active['stage']}" if active else "No active experiment"
	details = []
	trends = []
	for row in reversed(rows):
		plan = row["plan"]
		shipping = row.get("shipping", {})
		release = row.get("release", {})
		primary = plan["primary"]
		start = row.get("baseline", {}).get(primary, {}).get("median")
		end = row.get("candidate", {}).get(primary, {}).get("median")
		if start is not None and end is not None:
			trends.append((row["timestamp"][:10], primary, f"{start:.3f}", f"{end:.3f}", row["stage"]))
		ci = ", ".join(f"{item['name']} {item['result']}" for item in shipping.get("checks", [])) or "Pending"
		heading = escape(f"{row['id']} · {row['stage']}")
		references = ", ".join(row.get("changed_files", [])) or ", ".join(plan["scope"])
		details.append(
			f"<details><summary>{heading}</summary><p>{escape(plan['hypothesis'])}</p>"
			f"{table(('Check', 'Baseline', 'Candidate'), metric_lines(row))}"
			f"<p>{escape(row.get('reason', 'Collecting evidence'))}</p>"
			f"<p>{escape(row.get('lesson', ''))}</p><p>Files · {escape(references)}</p>"
			f"<p>CI · {escape(ci)} · "
			f"{link(shipping.get('url', ''), 'Pull request' if shipping.get('url') else 'PR pending')} · "
			f"{link(release.get('url', ''), release.get('tag', 'Release pending or inapplicable'))}</p></details>"
		)
	backlog = table(
		("Opportunity", "Category", "Status", "Risk"),
		[(item["title"], item["category"], item["status"], item["risk"]) for item in history.backlog()],
	)
	reports = "".join(
		f"<details><summary>{escape(path.stem)}</summary><pre>{escape(path.read_text())}</pre></details>"
		for path in sorted((history.root / "daily_reports").glob("*.md"), reverse=True)
	)
	limits = history.root / "findings" / "environment.md"
	limitations = limits.read_text() if limits.exists() else "No environment findings recorded."
	destination = Path(output)
	write(
		destination,
		f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>BenchPress Research</title>
<style>
* {{ box-sizing: border-box }} body {{ margin: 0; background: #eef3f1; color: #15352f; font: 16px/1.5 system-ui,sans-serif }}
main {{ max-width: 1040px; margin: auto; padding: 40px 24px }} h1 {{ font-size: clamp(2rem,6vw,3.4rem); margin: 0 }}
header {{ border-bottom: 2px solid #264d43; padding-bottom: 15px }} header p {{ margin: 4px 0 0 }}
dl {{ display: grid; grid-template-columns: repeat(auto-fit,minmax(145px,1fr)); gap: 12px; margin: 24px 0 }}
dl div, details, table {{ background: white; border: 1px solid #bdcec7; border-radius: 8px }} dl div {{ padding: 14px }}
dt {{ font-size: .88rem }} dd {{ margin: 4px 0 0; font-size: 1.9rem; font-weight: 700 }}
h2 {{ margin: 30px 0 8px }} details {{ padding: 12px; margin: 8px 0 }} summary {{ cursor: pointer; font-weight: 650 }}
a {{ color: #005f50 }} summary:focus-visible, a:focus-visible {{ outline: 2px solid #005f50; outline-offset: 3px }}
.scroll {{ overflow-x: auto }} table {{ width: 100%; border-spacing: 0 }}
th, td {{ text-align: left; padding: 10px 12px; border-bottom: 1px solid #dfe9e4 }} th {{ background: #dcebe5 }}
pre {{ white-space: pre-wrap; overflow-wrap: anywhere; font: inherit }}
</style>
<main><header><h1>BenchPress Research</h1><p>{escape(activity)}</p></header><dl>{count}</dl>
<section><h2>Experiments</h2>{"".join(details) or "<p>No experiment evidence recorded.</p>"}</section>
<section><h2>Performance history</h2>{table(("Date", "Metric", "Baseline", "Candidate", "Decision"), reversed(trends)) if trends else "<p>No paired measurements recorded.</p>"}</section>
<section><h2>Research backlog</h2>{backlog}</section>
<section><h2>Daily reports</h2>{reports or "<p>No reports recorded.</p>"}</section>
<section><h2>Environment</h2><pre>{escape(limitations)}</pre></section></main></html>
""",
	)
	return destination
