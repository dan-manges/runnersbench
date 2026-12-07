#!/usr/bin/env python3
"""Run .rwx/bench.yml on RWX for one repetition and fetch its results.

Starts the run with the rwx CLI for the current commit, waits for it, downloads
result.json and docker.json, times the 1 GiB cache layer's upload and restore,
and adds queue and job times from the run's task timestamps. Needs the rwx CLI,
RWX_ACCESS_TOKEN and RUNNER_SPEC with an "rwx" object naming the definition.
"""

import argparse
import json
import os
import subprocess
import sys
import tempfile
from datetime import datetime

# Starting, waiting and downloading are quick; the run itself is bounded by the job's timeout.
CLI_TIMEOUT = 120


def rwx(*args, timeout=CLI_TIMEOUT, check=True):
    proc = subprocess.run(["rwx", *args], capture_output=True, text=True, timeout=timeout)
    if check and proc.returncode != 0:
        sys.exit(f"rwx {' '.join(args)} exited {proc.returncode}: {(proc.stderr or proc.stdout)[-1000:]}")
    return proc.stdout


def seconds_between(start, end):
    if not start or not end:
        return None
    parse = lambda v: datetime.fromisoformat(v.replace("Z", "+00:00"))
    return (parse(end) - parse(start)).total_seconds()


def passed(task):
    return bool(task) and task["Status"]["Result"] == "succeeded"


def artifact(run_id, task, name, workdir):
    path = os.path.join(workdir, f"{task}-{name}")
    rwx("artifacts", "download", run_id, "--task", task, name, "--output", path)
    with open(path) as f:
        return json.load(f)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    spec = json.loads(os.environ["RUNNER_SPEC"])
    github = {"repository": os.environ["GITHUB_REPOSITORY"], "run_id": os.environ["GITHUB_RUN_ID"],
              "run_attempt": os.environ["GITHUB_RUN_ATTEMPT"], "sha": os.environ["GITHUB_SHA"]}
    only = [k for k in os.environ.get("BENCH_ONLY", "").split(",") if k]
    wants = lambda key: not only or key in only

    # Naming the commit runs it as pushed, without a patch of the checkout's local changes.
    started = json.loads(rwx(
        "run", spec["rwx"]["definition"], "--json",
        "--init", f"commit-sha={github['sha']}", "--init", f"only={','.join(only)}",
        "--title", f"Benchmark {spec['label']} ({spec['rep']}) for GitHub run {github['run_id']}"))
    run_id = started["RunID"]
    print(f"::notice title=RWX run::{started['RunURL']}", flush=True)

    # Exits 1 when the run failed, still printing the run's JSON, which says which tasks did.
    out = rwx("results", run_id, "--wait", "--json", timeout=None, check=False)
    try:
        run = json.loads(out)
    except ValueError:
        sys.exit(f"Couldn't read the results of {started['RunURL']}: {out[-1000:]}")
    tasks = {t["Key"]: t for t in run["Tasks"]}
    bench = tasks.get("bench")
    if not passed(bench):
        # The text output is RWX's summary of what failed.
        print(subprocess.run(["rwx", "results", run_id], capture_output=True, text=True).stdout)
        sys.exit(f"Benchmark task did not pass (run {run['Status']['Result']}): {started['RunURL']}")

    with tempfile.TemporaryDirectory() as workdir:
        result = artifact(run_id, "bench", "result.json", workdir)
        if wants("docker"):
            result["benchmarks"]["docker"] = (artifact(run_id, "docker-cached", "docker.json", workdir)
                                              if passed(tasks.get("docker-cached")) else {"error": "docker tasks didn't finish"})
    if wants("cache"):
        save, restore = tasks.get("cache-save"), tasks.get("cache-restore")
        if passed(save) and passed(restore):
            result["benchmarks"]["cache"] = {
                "size_mb": 1024,
                # After the script ends: stopping the container and uploading the layer.
                "save_seconds": seconds_between(save["ExecutionFinishedAt"], save["CompletedAt"]),
                # Before the script starts: finding a runner and restoring the layers it uses.
                "restore_seconds": seconds_between(restore["StartedAt"], restore["ExecutionStartedAt"]),
            }
        else:
            result["benchmarks"]["cache"] = {"error": "cache tasks didn't finish"}

    result["spec"], result["github"] = spec, github
    # Like Buildkite's runnable_at to started_at: from the task's dependencies finishing to its script starting.
    result["timing"] = {
        "queue_seconds": seconds_between(bench["StartedAt"], bench["ExecutionStartedAt"]),
        "job_seconds": seconds_between(bench["ExecutionStartedAt"], bench["ExecutionFinishedAt"]),
    }
    result["rwx"] = {"run_url": started["RunURL"]}

    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, "w") as f:
        json.dump(result, f, indent=2)
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
