#!/usr/bin/env python3
"""Time a cold build of Plausible Analytics' production image with buildx, then a rebuild after a source
edit in a second job on a fresh runner: an Elixir release with npm-built assets, which fits a 4 vCPU, 8 GB runner.

Plausible is fetched at a pinned release, untimed, and the builds keep their result only in the build cache
(--output type=cacheonly), so no image export or load is timed.

With DOCKER_CACHE=gha the layers go through the GitHub Actions cache (type=gha), which needs
crazy-max/ghaction-github-runtime to expose the cache token. Otherwise the provider's own builder keeps
the layers between jobs (a persistent disk or a remote builder), so the builds pass no cache flags.

  docker.py cold <scope>                       build with nothing cached; writes docker-cold.json
  docker.py cached <scope> <cold.json>         edit one source file and rebuild; writes docker.json with both
  docker.py merge <docker dir> <results dir>   attach each runner's Docker results to its result.json
"""

import glob
import json
import os
import re
import shutil
import subprocess
import sys
import time
from urllib.parse import urlparse

TEMP = os.environ.get("RUNNER_TEMP", "/tmp")
# v3.2.2
PLAUSIBLE_SHA = "8ace1f34f6ebc1d6257ffdc6f9e5a16b6728045c"
# analyze.py only counts results that name this image, so builds of an earlier image never mix in.
IMAGE = f"plausible/analytics@{PLAUSIBLE_SHA}"
GHA = os.environ.get("DOCKER_CACHE", "gha") == "gha"
# Avrea serves type=gha from its own cache only when pointed at it.
GHA_URL = f",url_v2={os.environ['DOCKER_CACHE_URL']}" if os.environ.get("DOCKER_CACHE_URL") else ""
# The step that fetches and compiles the Elixir dependencies, most of a cold build; a rebuild should reuse it.
DEPS_STEP = "RUN mix local.hex"


def run(*cmd, cwd=None):
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if proc.returncode:
        # The stored error keeps only the end, so the job log gets enough to see the cause.
        print("\n".join(proc.stderr.splitlines()[-300:]), file=sys.stderr)
        errors = re.findall(r"^(?:#\d+ )?ERROR: (.*)$", proc.stderr, re.M)
        raise RuntimeError(f"{' '.join(cmd[:3])} exited {proc.returncode}: {errors[-1] if errors else proc.stderr[-600:]}")
    return proc.stderr


def fetch(result):
    path = os.path.join(TEMP, "plausible")
    shutil.rmtree(path, ignore_errors=True)
    os.makedirs(path)
    start = time.monotonic()
    run("git", "init", "-q", cwd=path)
    run("git", "fetch", "-q", "--depth=1", "--no-tags", "https://github.com/plausible/analytics.git", PLAUSIBLE_SHA, cwd=path)
    run("git", "checkout", "-q", "--detach", "FETCH_HEAD", cwd=path)
    result["fetch_seconds"] = time.monotonic() - start
    return path


def build(path, *args):
    start = time.monotonic()
    log = run("docker", "buildx", "build", "--progress=plain", "--output", "type=cacheonly", "--provenance=false", "--sbom=false", *args, path)
    return time.monotonic() - start, log


def cache_hosts():
    """Where type=gha sends the layers; providers with their own Actions cache point these at it."""
    urls = [os.environ.get("DOCKER_CACHE_URL"), os.environ.get("ACTIONS_RESULTS_URL"), os.environ.get("ACTIONS_CACHE_URL")]
    return sorted({urlparse(u).hostname for u in urls if u})


def cache_lines(log):
    """BuildKit's lines about importing or exporting the cache, which say why a rebuild missed it."""
    return "\n".join(line for line in log.splitlines()
                     if re.search(r"cache|error|warn|not found|unauthori[sz]ed|forbidden|denied|\b[45]\d\d\b", line, re.I))


def export_error(log):
    """With ignore-error=true a failed cache export doesn't fail the build, so find BuildKit's error in its log."""
    lines = log.splitlines()
    for i, line in enumerate(lines):
        found = re.match(r"#\d+ ERROR: (.*)", line)
        if found:
            detail = [found.group(1)] + [l.strip() for l in lines[i + 1:i + 2] if l.startswith("RESPONSE")]
            return re.sub(r"/[0-9a-f-]{36}", "/…", " ".join(detail))
    return None


def write(name, result):
    with open(os.path.join(TEMP, name), "w") as f:
        # The Actions jobs record which run they belong to for merge; Buildkite attaches its results itself.
        where = {"slug": os.environ["BENCH_SLUG"], "rep": int(os.environ["BENCH_REP"])} if "BENCH_SLUG" in os.environ else {}
        json.dump({**result, **where}, f)
    print(json.dumps(result, indent=2))


def cold(scope):
    result = {"image": IMAGE, "cache": os.environ.get("DOCKER_CACHE", "gha")}
    if GHA:
        result["cache_hosts"] = cache_hosts()
    try:
        path = fetch(result)
        # --no-cache because some providers' builders keep layers from earlier runs.
        result["build_seconds"], _ = build(path, "--no-cache")
        if GHA:
            # Saving to the Actions cache isn't part of the timed build: rerun from the local cache to export it.
            # Concurrent jobs upload the same base image layers; some cache servers reject all but the first.
            try:
                _, log = build(path, "--cache-to", f"type=gha,scope={scope},mode=max,ignore-error=true{GHA_URL}")
            except RuntimeError as e:
                result["cache_export_error"] = str(e)
            else:
                print(cache_lines(log), file=sys.stderr)
                if error := export_error(log):
                    result["cache_export_error"] = error
    except Exception as e:
        result["error"] = str(e)
    write("docker-cold.json", result)


def cached(scope, cold_path):
    try:
        with open(cold_path) as f:
            result = json.load(f)
        result.pop("slug", None)
        result.pop("rep", None)
    except (OSError, ValueError):
        result = {"image": IMAGE, "error": "the cold build job didn't finish"}
    try:
        path = fetch({})
        with open(os.path.join(path, "lib", "plausible_web", "router.ex"), "a") as f:
            f.write("# edited by bench/docker.py\n")
        seconds, log = build(path, *(["--cache-from", f"type=gha,scope={scope}{GHA_URL}"] if GHA else []))
        step = re.search(rf"^(#\d+) \[[^\]]*\] {re.escape(DEPS_STEP)}", log, re.M)
        if step and f"\n{step.group(1)} CACHED" in log:
            result["cached_seconds"] = seconds
        else:
            print(cache_lines(log), file=sys.stderr)
            if "cache_export_error" in result:
                result.setdefault("error", f"the cold build couldn't save its layers to the cache: {result['cache_export_error']}")
            result.setdefault("error", "the cached build didn't reuse the Elixir dependencies layer")
    except Exception as e:
        result.setdefault("error", str(e))
    write("docker.json", result)


def merge(docker_dir, results_dir):
    # A cold result stands on its own when the cached job didn't finish. A single downloaded artifact lands
    # in the directory itself rather than a subdirectory, so search at any depth.
    found = {}
    for name in ("docker-cold.json", "docker.json"):
        for path in glob.glob(os.path.join(docker_dir, "**", name), recursive=True):
            docker = json.load(open(path))
            found[(docker.pop("slug"), docker.pop("rep"))] = docker
    for path in glob.glob(os.path.join(results_dir, "**", "result.json"), recursive=True):
        with open(path) as f:
            result = json.load(f)
        spec = result.get("spec", {})
        # Buildkite and RWX results carry their own Docker builds, and CircleCI doesn't run them yet.
        if (spec.get("os") == "macos" or "buildkite" in spec or "circleci" in spec or "rwx" in spec
                or spec.get("docker") is False):
            continue
        docker = found.get((spec.get("slug"), spec.get("rep")), {"error": "the docker jobs didn't finish"})
        result.setdefault("benchmarks", {})["docker"] = docker
        with open(path, "w") as f:
            json.dump(result, f, indent=2)


if __name__ == "__main__":
    command, *args = sys.argv[1:]
    {"cold": cold, "cached": cached, "merge": merge}[command](*args)
