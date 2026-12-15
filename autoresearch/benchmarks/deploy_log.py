import importlib
import json
import sys
from pathlib import Path
from time import perf_counter_ns


def workloads():
	prefix = [
		"=== Downloading app ===",
		"=== Step 3/11: Creating the container [container @2.4s] ===",
	]
	ordinary = [
		f"Resolving dependency {index:04d} from the synthetic development fixture" for index in range(2500)
	]
	return {
		"complete": "\n".join(
			[*prefix, *ordinary, "=== Step 11/11: Deploy complete [complete @69.1s] ===", "finished"]
		),
		"failed": "\n".join([*prefix, *ordinary[:170], "=== Deploy failed: test failure ==="]),
		"legacy": "\n".join(["=== Downloading app ===", *ordinary[:22], "legacy end"]),
	}


def validate(scan, cases):
	happy, fail, legacy = (scan(cases[key]) for key in ("complete", "failed", "legacy"))
	assert (happy.step, happy.completed, happy.elapsed, happy.failure, happy.last_line) == (
		"Deploy complete",
		True,
		69.1,
		"",
		"finished",
	)
	assert (fail.step, fail.completed, fail.elapsed, fail.failure, fail.last_line) == (
		"Creating the container",
		False,
		2.4,
		"test failure",
		"=== Deploy failed: test failure ===",
	)
	assert (legacy.step, legacy.elapsed, legacy.last_line) == ("Downloading app", None, "legacy end")
	assert scan("").last_line == ""
	assert scan("  === Deploy failed: failure ===\r\n\n ").failure == "failure"


def main():
	checkout, mode = sys.argv[1:]
	checkout = Path(checkout).resolve()
	sys.path.insert(0, str(checkout))
	module = importlib.import_module("benchpress.deploy_pipeline")
	assert Path(module.__file__).resolve().is_relative_to(checkout)
	cases = workloads()
	validate(module.scan_log, cases)
	if mode == "metric":

		def sample():
			start = perf_counter_ns()
			for _ in range(25):
				for message in cases.values():
					module.scan_log(message)
			return (perf_counter_ns() - start) / 1_000_000

		for _ in range(2):
			sample()
		print("BP_AR_METRIC " + json.dumps([sample() for _ in range(11)]))
	else:
		print("Deploy-log contract passed for complete, failed, legacy and empty logs")


if __name__ == "__main__":
	main()
