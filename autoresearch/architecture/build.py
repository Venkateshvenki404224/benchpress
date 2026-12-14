from pathlib import Path

from excalidraw_builder import arrow, card, connect, point, save, text, zone

text(30, 22, "BenchPress AutoResearch", 32)
text(30, 67, "One measured experiment per Codex session", 17)
zone(20, 115, 390, 400, "Research session", "green")
zone(430, 115, 390, 400, "Trusted evaluation", "blue")
zone(840, 115, 390, 400, "Publication gates", "purple")
plan = card(
	43,
	192,
	345,
	115,
	"Freeze the experiment",
	"Select a hypothesis and pin the base.",
	"program.md · experiments/",
	"green",
)
history = card(
	43,
	370,
	345,
	115,
	"Persist research memory",
	"Record evidence and unfinished work.",
	"research/ · results.tsv",
	"green",
)
baseline = card(
	453,
	192,
	345,
	115,
	"Collect baseline",
	"Measure the base in a clean worktree.",
	"engine/evaluation.py",
	"blue",
)
candidate = card(
	453,
	370,
	345,
	115,
	"Evaluate candidate",
	"Run frozen checks and compare results.",
	"benchmarks/ · config.json",
	"blue",
)
review = card(
	863,
	192,
	345,
	115,
	"Review exact commit",
	"Verify independent review and CI.",
	"engine/shipping.py",
	"purple",
)
release = card(
	863,
	370,
	345,
	115,
	"Reconcile merged changes",
	"Publish eligible experimental releases.",
	"version-16-codex",
	"purple",
)
connect(plan, baseline, "green")
arrow(baseline, candidate, "blue", point(baseline, "bottom"), point(candidate, "top"))
connect(candidate, history, "blue")
arrow(review, release, "purple", point(review, "bottom"), point(release, "top"))
connect(candidate, review, "purple")
save(str(Path(__file__).with_name("cycle.excalidraw")))
