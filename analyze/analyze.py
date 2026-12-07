#!/usr/bin/env python3
"""Summarise benchmark results into a Markdown report.

Accepts result files written by bench/run.py, or combined results.json files
written by this script, and any directories containing them. Multiple samples
of the same runner label are reduced to their median.
"""

import argparse
import json
import math
import os
import statistics
import subprocess
from collections import defaultdict
from datetime import datetime, timezone


def load(paths):
    results = {}
    for path in paths:
        files = [path] if os.path.isfile(path) else [
            os.path.join(root, name) for root, _, names in os.walk(path) for name in names if name.endswith(".json")
        ]
        for file in sorted(files):
            with open(file) as f:
                data = json.load(f)
            for result in data if isinstance(data, list) else [data]:
                if "benchmarks" not in result:
                    continue
                gh, spec = result["github"], result["spec"]
                key = (gh["run_id"], gh["run_attempt"], spec.get("label"), spec.get("rep"))
                if "timing" in results.get(key, {}) and "timing" not in result:
                    continue
                results[key] = result
    return list(results.values())


def apply_providers(results, path):
    """Refresh each result's spec (name, price, ...) from providers.json, so stored results don't need re-running."""
    with open(path) as f:
        specs = {r["label"]: r for r in json.load(f)["runners"]}
    for r in results:
        spec = specs.get(r["spec"].get("label"))
        if spec:  # The entry replaces the stored one, so a field removed from providers.json goes too.
            r["spec"] = {**spec, **{k: r["spec"][k] for k in ("rep", "slug") if k in r["spec"]}}


def job_name(spec):
    return f"{spec['label']} ({spec['rep']})"


def parse_time(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00")) if value else None


def add_job_timing(results):
    """Add queue and job durations from the GitHub API; needs `gh` and a token with actions:read."""
    runs = {(r["github"]["repository"], r["github"]["run_id"], r["github"]["run_attempt"]) for r in results if "timing" not in r}
    jobs = {}
    for repo, run_id, attempt in runs:
        out = subprocess.run(
            ["gh", "api", "--paginate", f"repos/{repo}/actions/runs/{run_id}/attempts/{attempt}/jobs",
             "--jq", ".jobs[] | [.name, .created_at, .started_at, .completed_at] | @tsv"],
            capture_output=True, text=True, check=True,
        ).stdout
        for line in out.splitlines():
            name, created, started, completed = (line.split("\t") + [""] * 4)[:4]
            jobs[(run_id, attempt, name)] = (parse_time(created), parse_time(started), parse_time(completed))
    for r in results:
        if "timing" in r:  # Buildkite, CircleCI and RWX results carry their own queue times.
            continue
        created, started, completed = jobs.get((r["github"]["run_id"], r["github"]["run_attempt"], job_name(r["spec"])), (None,) * 3)
        r["timing"] = {
            "queue_seconds": (started - created).total_seconds() if created and started else None,
            "job_seconds": (completed - started).total_seconds() if started and completed else None,
        }


def get(obj, *path):
    for key in path:
        if not isinstance(obj, dict) or obj.get(key) is None:
            return None
        obj = obj[key]
    return obj


def billed_seconds(seconds, billing):
    """What a job of this length is charged for: `grace_seconds` past a boundary are free, then the
    remainder rounds up to a whole `increment_seconds`, with at least `minimum_seconds` charged."""
    increment = billing.get("increment_seconds", 1)
    chargeable = max(seconds - billing.get("grace_seconds", 0), 0)
    return max(math.ceil(chargeable / increment) * increment, billing.get("minimum_seconds", 0))


def billing_label(billing):
    if not billing:
        return None
    if billing.get("increment_seconds", 1) == 1:
        parts = ["per second"]
    elif billing.get("grace_seconds"):
        parts = [f"per minute, rounded up after {billing['grace_seconds']} s"]
    else:
        parts = ["per minute, rounded up"]
    if billing.get("minimum_seconds"):
        parts.append(f"{billing['minimum_seconds'] // 60} min minimum")
    return ", ".join(parts)


CONTAINERS = {"docker", "podman", "lxc", "lxc-libvirt", "systemd-nspawn", "rkt", "wsl", "proot", "pouch",
              "container-other"}


def virtualization(system):
    """The VM layer, plus "+ container" when the job also runs in a container.

    systemd-detect-virt reports a container whenever it finds markers like /.dockerenv, which VM images built
    from Docker images keep. So a container only counts when the root filesystem is an overlay.
    """
    raw = system.get("virtualization")
    layers = system.get("virtualization_layers")
    if layers:
        vm, container = layers.get("vm"), layers.get("container")
    elif raw in CONTAINERS:
        vm, container = (get(system, "cpu", "hypervisor") or "").lower() or None, raw
    else:
        vm, container = raw, None
    if container and (get(system, "disk", "mount") or "").startswith("overlay"):
        return f"{vm} + container" if vm else "container"
    return vm or raw


# A Redis build, PostHog's lint and type check, and Zod's tests back to back, priced as one job so per-minute
# rounding weighs about as much as it does on a real CI run. Macs skip the type check: it needs more memory than
# the smallest ones have.
CI_JOB = ["compile_redis", "posthog_lint", "posthog_typecheck", "zod_test"]
CI_JOB_MACOS = [key for key in CI_JOB if key != "posthog_typecheck"]


def ci_job_seconds(r):
    keys = CI_JOB_MACOS if get(r, "spec", "os") == "macos" else CI_JOB
    parts = [get(r, "benchmarks", key, "seconds") for key in keys]
    return None if None in parts else sum(parts)


def docker_seconds(key):
    # Earlier results timed a different image, so only builds of Plausible's count.
    def extract(r):
        if not (get(r, "benchmarks", "docker", "image") or "").startswith("plausible/analytics@"):
            return None
        return get(r, "benchmarks", "docker", key)
    return extract


# The CI job, then the cold and cached Docker builds, each its own job. Macs have no Docker, so theirs is the CI
# job alone. A Linux runner missing a Docker build gets no total rather than one that looks faster.
def ci_total_jobs(r):
    jobs = [ci_job_seconds(r)]
    if get(r, "spec", "os") != "macos":
        jobs += [docker_seconds("build_seconds")(r), docker_seconds("cached_seconds")(r)]
    return None if None in jobs else jobs


def ci_total_seconds(r):
    jobs = ci_total_jobs(r)
    return None if jobs is None else sum(jobs)


def ci_total_cost(r):
    price, jobs = get(r, "spec", "price_per_minute"), ci_total_jobs(r)
    if price is None or jobs is None:
        return None
    return price * sum(billed_seconds(s, get(r, "spec", "billing") or {}) for s in jobs) / 60


# Assigned to providers in alphabetical order; the site and README both read them from data.json.
# Pinned per provider so adding one doesn't recolour the others.
COLORS = {
    "archil": "#66a80f", "avrea": "#4269d0", "beam": "#228be6", "blaze": "#c92a2a", "bitrise": "#492f5c", "blacksmith": "#efb118", "boat": "#ff725c", "buildkite": "#6cc5b0", "celesto": "#3ca951",
    "checklane": "#ff8ab7", "circleci": "#343a40", "coreload": "#862e9c", "depot": "#a463f2", "fasterci": "#0b7285", "flamewill": "#97bbf5", "github": "#9c6b4e", "groundbox": "#9498a0", "heaven": "#f08c00",
    "homemade": "#a9c934", "incredibuild": "#ae3ec9", "instabox": "#2e9fd8", "jog": "#1c32ff", "latchkey": "#cc33aa", "luxor": "#2f4b7c", "monkci": "#5f3dc4", "namespace": "#d6336c", "runcloud": "#087f5b", "runjob": "#c2255c", "runloft": "#e8590c", "runson": "#20c997", "rwx": "#1864ab", "starsling": "#8f2d56", "tuist": "#b197fc", "ubicloud": "#8c8c1a", "warpbuild": "#00a3a3",
}
DEFAULT_COLOR = "#64748b"

# For results recorded before run.py kept ipinfo's "loc". Keyed by the location shown on the site.
CITY_COORDINATES = {
    "Ashburn, US": (39.04, -77.49), "Boardman, US": (45.84, -119.70), "Chicago, US": (41.88, -87.63),
    "Des Moines, US": (41.59, -93.62), "Falkenstein, DE": (50.48, 12.37), "Frankfurt am Main, DE": (50.11, 8.68),
    "Gravelines, FR": (50.99, 2.13), "Helsinki, FI": (60.17, 24.94), "Las Vegas, US": (36.17, -115.14),
    "London, GB": (51.51, -0.13), "Martinez, US": (38.02, -122.13), "Phoenix, US": (33.45, -112.07),
    "Roubaix, FR": (50.69, 3.18), "San Jose, US": (37.34, -121.89), "Seattle, US": (47.61, -122.33),
    "Stockholm, SE": (59.33, 18.07), "Strasbourg, FR": (48.57, 7.75), "Warrenton, US": (38.71, -77.80),
}


def coordinates(network, location):
    try:
        lat, lon = (float(x) for x in network["loc"].split(","))
        return [lat, lon]
    except (KeyError, AttributeError, ValueError):
        known = CITY_COORDINATES.get(location)
        return list(known) if known else None


# (key, column header, extractor, higher_is_better), grouped. Real workloads come first: the hardware tests are
# synthetic and a machine can be tuned for them, so they come last.
METRIC_GROUPS = [
    ("Real-world workloads", [
        ("ci_job", "CI total (s)", ci_total_seconds, False),
        ("ci_cost", "$ for CI total", ci_total_cost, False),
        ("zod_test", "Zod tests (s)", lambda r: get(r, "benchmarks", "zod_test", "seconds"), False),
        ("posthog_typecheck", "PostHog type check (s)", lambda r: get(r, "benchmarks", "posthog_typecheck", "seconds"), False),
        ("posthog_lint", "PostHog lint (s)", lambda r: get(r, "benchmarks", "posthog_lint", "seconds"), False),
        ("redis_build", "Redis build (s)", lambda r: get(r, "benchmarks", "compile_redis", "seconds"), False),
        ("docker_build", "Plausible Docker build (s)", docker_seconds("build_seconds"), False),
        ("docker_cached", "Plausible Docker build, cached (s)", docker_seconds("cached_seconds"), False),
    ]),
    ("CI platform", [
        ("queue", "Queue (s)", lambda r: get(r, "timing", "queue_seconds"), False),
        ("apt_install", "Package install (s)", lambda r: get(r, "benchmarks", "apt_install", "seconds"), False),
        ("cache_restore", "Cache restore 1 GB (s)", lambda r: get(r, "benchmarks", "cache", "restore_seconds"), False),
        ("cache_save", "Cache save 1 GB (s)", lambda r: get(r, "benchmarks", "cache", "save_seconds"), False),
    ]),
    ("Hardware tests", [
        ("cpu_single", "CPU 1 thread (events/s)", lambda r: get(r, "benchmarks", "cpu_single", "events_per_second"), True),
        ("cpu_multi", "CPU all threads (events/s)", lambda r: get(r, "benchmarks", "cpu_multi", "events_per_second"), True),
        ("memory", "Memory bandwidth (MiB/s)", lambda r: get(r, "benchmarks", "memory", "mib_per_second"), True),
        ("seq_read", "Seq read (MB/s)", lambda r: get(r, "benchmarks", "disk", "seq_read", "mb_per_second"), True),
        ("seq_write", "Seq write (MB/s)", lambda r: get(r, "benchmarks", "disk", "seq_write", "mb_per_second"), True),
        ("rand_read", "4k rand read (IOPS)", lambda r: get(r, "benchmarks", "disk", "rand_read", "iops"), True),
        ("rand_write", "4k rand write (IOPS)", lambda r: get(r, "benchmarks", "disk", "rand_write", "iops"), True),
        ("fsync", "fsync writes (/s)", lambda r: get(r, "benchmarks", "fsync", "writes_per_second"), True),
        ("download", "Download (MB/s)", lambda r: get(r, "benchmarks", "download", "mb_per_second"), True),
    ]),
]
METRICS = [m for _, metrics in METRIC_GROUPS for m in metrics]
METRIC_GROUP = {m[0]: group for group, metrics in METRIC_GROUPS for m in metrics}


def fmt(value, header=""):
    if value is None:
        return "–"
    if header.startswith("$"):
        return f"${value:.4f}"
    if abs(value) >= 100:
        return f"{value:,.0f}"
    return f"{value:.1f}"


def table(headers, rows):
    lines = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    lines += ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
    return "\n".join(lines)


def summarise(results):
    """One entry per runner label, with hardware details and medians across its samples."""
    by_label = defaultdict(list)
    for r in results:
        by_label[(r["spec"].get("provider"), r["spec"].get("label"))].append(r)

    runners = []
    for (provider, label), samples in by_label.items():
        samples.sort(key=lambda r: r["started_at"])
        spec, system = samples[-1]["spec"], samples[-1]["system"]
        mem = get(system, "memory", "total_bytes")
        disk = get(system, "disk", "total_bytes")
        net = system.get("network") or {}
        location = ", ".join(filter(None, [net.get("city"), net.get("country")])) or None
        medians, ranges = {}, {}
        for key, _, extract, _ in METRICS:
            values = [v for v in map(extract, samples) if v is not None]
            medians[key] = statistics.median(values) if values else None
            ranges[key] = [min(values), max(values)] if len(values) > 1 else None
        runners.append({
            "provider": provider,
            "provider_name": spec.get("name") or provider,
            "label": label,
            "arch": spec.get("arch"),
            "platform": "macos" if spec.get("os") == "macos" else spec.get("arch"),
            "price_per_minute": spec.get("price_per_minute"),
            "billing": billing_label(spec.get("billing")),
            "pricing_caveat": spec.get("pricing_caveat"),
            "cpu_models": sorted({get(r, "system", "cpu", "model") or "?" for r in samples}),
            "vcpus": get(system, "cpu", "available_cpus"),
            "memory_gib": round(mem / 2**30, 1) if mem else None,
            "disk_gb": round(disk / 1e9) if disk else None,
            "virtualization": virtualization(system),
            "location": location,
            "coordinates": coordinates(net, location),
            "network": net.get("org"),
            "medians": medians,
            "ranges": ranges,
            "sample_count": len(samples),
            "measured_at": samples[-1]["started_at"],
            "run_url": f"https://github.com/{samples[-1]['github']['repository']}/actions/runs/{samples[-1]['github']['run_id']}",
        })
    runners.sort(key=lambda x: (x["platform"] or "", x["provider"] or "", x["label"] or ""))

    errors = [
        {"label": r["spec"].get("label"), "run_id": r["github"]["run_id"], "benchmark": name,
         "error": str(b["error"]).splitlines()[0]}
        for r in results for name, b in r["benchmarks"].items() if isinstance(b, dict) and "error" in b
    ]
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "sample_count": len(results),
        "benchmark_versions": sorted({r.get("benchmark_version") for r in results}, key=lambda v: (v is None, v)),
        "runs": [
            {"run_id": run_id, "url": f"https://github.com/{repo}/actions/runs/{run_id}"}
            for repo, run_id in sorted({(r["github"]["repository"], r["github"]["run_id"]) for r in results})
        ],
        "metrics": [{"key": k, "label": h, "higher_is_better": hib, "group": METRIC_GROUP[k]}
                    for k, h, _, hib in METRICS],
        "runners": runners,
        "colors": {p: COLORS.get(p, DEFAULT_COLOR) for p in sorted({x["provider"] for x in runners})},
        "errors": errors,
    }


def report(summary):
    runners = summary["runners"]
    info_rows = [
        [x["provider"], f"`{x['label']}`", "<br>".join(x["cpu_models"]), x["vcpus"] or "–",
         x["memory_gib"] or "–", x["disk_gb"] or "–", x["virtualization"] or "–", x["location"] or "–",
         x["network"] or "–", x["sample_count"]]
        for x in runners
    ]

    bench_rows = []
    for x in runners:
        cells = [x["provider"], f"`{x['label']}`"]
        for key, header, _, higher_is_better in METRICS:
            # Costs that leave out a plan or other fees are shown, but can't be the cheapest.
            column = [y["medians"][key] for y in runners
                      if y["medians"][key] is not None and not (key == "ci_cost" and y["pricing_caveat"])]
            best = (max if higher_is_better else min)(column) if len(column) > 1 else None
            value = x["medians"][key]
            text = fmt(value, header)
            if x["ranges"][key] and x["ranges"][key][0] != x["ranges"][key][1]:
                text += f" ({' to '.join(fmt(v, header) for v in x['ranges'][key])})"
            if key == "ci_cost" and value is not None and x["pricing_caveat"]:
                text += "\\*"
            caveated = key == "ci_cost" and x["pricing_caveat"]
            cells.append(f"**{text}**" if value is not None and value == best and not caveated else text)
        bench_rows.append(cells)

    sections = [
        "# Runner benchmark report",
        f"Benchmark version {', '.join(str(v) for v in summary['benchmark_versions'])}. "
        f"{summary['sample_count']} samples from {len(summary['runs'])} workflow run(s). "
        "Benchmark values are medians across samples, with the lowest to highest sample in brackets; "
        "the best median in each column is bold.",
        "## Runners",
        table(["Provider", "Label", "CPU", "vCPUs", "Memory (GiB)", "Disk (GB)", "Virtualization", "Location",
               "Network", "Samples"], info_rows),
        "## Benchmarks",
        table(["Provider", "Label"] + [h for _, h, _, _ in METRICS], bench_rows),
    ]
    caveats = [x for x in runners if x["pricing_caveat"]]
    if caveats:
        sections.append("\\* Not plain pay-as-you-go, so the cost above leaves out:\n\n"
                        + "\n".join(f"- `{x['label']}`: {x['pricing_caveat']}" for x in caveats))
    if summary["errors"]:
        sections += ["## Errors", "\n".join(f"- `{e['label']}` {e['benchmark']}: {e['error']}" for e in summary["errors"])]
    return "\n\n".join(sections) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", help="result files or directories")
    parser.add_argument("--job-timing", action="store_true", help="fetch queue times from the GitHub API")
    parser.add_argument("--providers", help="refresh runner specs (name, price, ...) from this providers.json")
    parser.add_argument("--json", help="write combined results to this file")
    parser.add_argument("--markdown", help="write the report to this file instead of stdout")
    parser.add_argument("--summary", help="write per-runner medians and samples (used by the Pages site) to this file")
    args = parser.parse_args()

    results = load(args.paths)
    if not results:
        parser.error("no results found")
    if args.job_timing:
        add_job_timing(results)
    if args.providers:
        apply_providers(results, args.providers)

    for path in (args.json, args.markdown, args.summary):
        if path:
            os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    if args.json:
        with open(args.json, "w") as f:
            json.dump(results, f, indent=2)
    summary = summarise(results)
    if args.providers:
        with open(args.providers) as f:
            providers = json.load(f)
        summary["compliance"] = providers.get("compliance", {})
        for runner in summary["runners"]:
            runner["website"] = providers.get("websites", {}).get(runner["provider"])
    if args.summary:
        with open(args.summary, "w") as f:
            json.dump(summary, f, indent=1)
    text = report(summary)
    if args.markdown:
        with open(args.markdown, "w") as f:
            f.write(text)
    else:
        print(text)


if __name__ == "__main__":
    main()
