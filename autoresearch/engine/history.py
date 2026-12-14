import csv
import fcntl
import io
import json
import os
import tempfile
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

FIELDS = (
	"id",
	"timestamp",
	"base",
	"candidate",
	"category",
	"hypothesis",
	"metric",
	"baseline",
	"measurement",
	"tests",
	"review",
	"decision",
	"pr_url",
	"notes",
)
FINAL = {"accepted", "rejected", "blocked"}


class ResearchError(RuntimeError):
	pass


def read(path):
	return json.loads(path.read_text())


def write(path, content):
	path.parent.mkdir(parents=True, exist_ok=True)
	fd, temporary = tempfile.mkstemp(dir=path.parent)
	name = Path(temporary)
	try:
		with os.fdopen(fd, "w", encoding="utf-8") as file:
			file.write(content)
			file.flush()
			os.fsync(file.fileno())
		os.replace(name, path)
		directory = os.open(path.parent, os.O_DIRECTORY)
		try:
			os.fsync(directory)
		finally:
			os.close(directory)
	finally:
		name.unlink(missing_ok=True)


def save(path, data):
	write(path, json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + "\n")


def now(config):
	return datetime.now(ZoneInfo(config["timezone"])).isoformat(timespec="seconds")


class History:
	def __init__(self, root, runtime):
		self.root = root
		self.runtime = runtime
		self.ledger = root / "results.tsv"

	@contextmanager
	def lock(self):
		self.runtime.mkdir(parents=True, exist_ok=True)
		with (self.runtime / "research.lock").open("a") as file:
			try:
				fcntl.flock(file, fcntl.LOCK_EX | fcntl.LOCK_NB)
			except BlockingIOError as exc:
				raise ResearchError("A research command is already running") from exc
			self.reconcile()
			yield

	def records(self):
		return [read(path) for path in sorted((self.root / "experiments").glob("*.json"))]

	def backlog(self):
		return read(self.root / "backlog.json")

	def record(self, identifier):
		if not identifier or not all(
			char.isascii() and (char.isalnum() or char == "-") for char in identifier
		):
			raise ResearchError("Invalid experiment ID")
		path = self.root / "experiments" / f"{identifier}.json"
		if not path.is_file():
			raise ResearchError(f"Unknown experiment {identifier}")
		return read(path)

	def update(self, record):
		save(self.root / "experiments" / (record["id"] + ".json"), record)
		self.reconcile()

	def reconcile(self):
		existing = self.ledger.read_text() if self.ledger.exists() else ""
		logged = {row["id"] for row in csv.DictReader(io.StringIO(existing), delimiter="\t")}
		output = io.StringIO()
		writer = csv.DictWriter(output, fieldnames=FIELDS, delimiter="\t", lineterminator="\n")
		if not existing:
			writer.writeheader()
		for record in self.records():
			if record["stage"] in FINAL and record["id"] not in logged:
				writer.writerow(
					{
						"id": record["id"],
						"timestamp": record["decided_at"],
						"base": record["base"],
						"candidate": record.get("candidate_sha", ""),
						"category": record["plan"]["category"],
						"hypothesis": record["plan"]["hypothesis"],
						"metric": record["plan"]["primary"],
						"baseline": record.get("baseline", {})
						.get(record["plan"]["primary"], {})
						.get("median", ""),
						"measurement": record.get("candidate", {})
						.get(record["plan"]["primary"], {})
						.get("median", ""),
						"tests": json.dumps(
							{key: value["status"] for key, value in record.get("candidate", {}).items()}
						),
						"review": record.get("review", {}).get("verdict", ""),
						"decision": record["stage"],
						"pr_url": record.get("shipping", {}).get("url", ""),
						"notes": record["reason"],
					}
				)
		if output.tell():
			write(self.ledger, existing + output.getvalue())
