<a href="https://runnersbench.com/"><img src="site/og.png" alt="runnersbench: CI runner benchmarks"></a>

<p align="center">
  <a href="https://runnersbench.com/"><img src="https://img.shields.io/badge/results-runnersbench.com-2b3445?style=flat-square" alt="Results"></a>
  <a href="https://github.com/lockyer-labs/runnersbench/actions/workflows/benchmark.yml"><img src="https://img.shields.io/github/actions/workflow/status/lockyer-labs/runnersbench/benchmark.yml?style=flat-square&label=benchmark&color=2b3445" alt="Benchmark workflow"></a>
  <img src="https://img.shields.io/badge/runs-daily-677286?style=flat-square" alt="Runs daily">
</p>

<p align="center">
  Sponsored by<br>
  <a href="https://go.polylane.com/runnersbench">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="site/polylane.svg">
      <img src="site/polylane-green.svg" alt="Polylane" height="36">
    </picture>
  </a>
</p>

Every runner runs the same script at the same moment, three times, and
[runnersbench.com](https://runnersbench.com/) publishes the median and the
spread.

## Providers

<!-- providers:start -->
| | Provider | Linux x64 | Linux arm64 | macOS | Compliance |
|---|---|:-:|:-:|:-:|---|
| ![](https://img.shields.io/badge/-%20-66a80f?style=flat-square) | [Archil](https://archil.com/) | ✓ |  |  | [SOC 2 Type II](https://archil.com/) |
| ![](https://img.shields.io/badge/-%20-4269d0?style=flat-square) | [Avrea](https://avrea.com/) | ✓ | ✓ | ✓ | [SOC 2 Type II · ISO 27001](https://avrea.com/trust-security) |
| ![](https://img.shields.io/badge/-%20-228be6?style=flat-square) | [Beam](https://www.beam.cloud/) | ✓ |  |  | [SOC 2 Type II](https://docs.beam.cloud/v2/security/security) |
| ![](https://img.shields.io/badge/-%20-492f5c?style=flat-square) | [Bitrise](https://bitrise.io/) | ✓ |  | ✓ | [SOC 2 Type II](https://bitrise.io/security) |
| ![](https://img.shields.io/badge/-%20-efb118?style=flat-square) | [Blacksmith](https://www.blacksmith.sh/) | ✓ | ✓ | ✓ | [SOC 2 Type II](https://www.blacksmith.sh/security) |
| ![](https://img.shields.io/badge/-%20-ff725c?style=flat-square) | [boat](https://boat.dev/) | ✓ |  |  | [SOC 2 in progress](https://docs.boat.dev/compliance) |
| ![](https://img.shields.io/badge/-%20-6cc5b0?style=flat-square) | [Buildkite](https://buildkite.com/) | ✓ |  |  | [SOC 2 Type II](https://buildkite.com/about/security/) |
| ![](https://img.shields.io/badge/-%20-3ca951?style=flat-square) | [Celesto](https://celesto.ai/) | ✓ |  |  | [SOC 2 in progress](https://trust.celesto.ai/) |
| ![](https://img.shields.io/badge/-%20-ff8ab7?style=flat-square) | [Checklane](https://checklane.sh/) | ✓ |  |  | – |
| ![](https://img.shields.io/badge/-%20-343a40?style=flat-square) | [CircleCI](https://circleci.com/) | ✓ |  |  | [SOC 2 Type II](https://circleci.com/security/) |
| ![](https://img.shields.io/badge/-%20-862e9c?style=flat-square) | [Coreload](https://coreload.com/) | ✓ |  |  | [SOC 2 Type I](https://coreload.com/security/) |
| ![](https://img.shields.io/badge/-%20-a463f2?style=flat-square) | [Depot](https://depot.dev/) | ✓ | ✓ | ✓ | [SOC 2 Type II](https://depot.dev/security) |
| ![](https://img.shields.io/badge/-%20-97bbf5?style=flat-square) | [FlameWill](https://flamewill.com/) |  | ✓ |  | – |
| ![](https://img.shields.io/badge/-%20-9c6b4e?style=flat-square) | [GitHub](https://github.com/features/actions) | ✓ | ✓ | ✓ | [SOC 2 Type II · ISO 27001](https://docs.github.com/en/enterprise-cloud@latest/admin/overview/accessing-compliance-reports-for-your-enterprise) |
| ![](https://img.shields.io/badge/-%20-9498a0?style=flat-square) | [Groundbox](https://groundbox.dev/) | ✓ | ✓ | ✓ | [SOC 2 in progress](https://trust.groundbox.dev/) |
| ![](https://img.shields.io/badge/-%20-f08c00?style=flat-square) | [Heaven](https://heaven.dev/) | ✓ |  |  | [SOC 2 in progress](https://heaven.dev/) |
| ![](https://img.shields.io/badge/-%20-a9c934?style=flat-square) | [Homemade](https://homemade.dev/) | ✓ |  |  | – |
| ![](https://img.shields.io/badge/-%20-2e9fd8?style=flat-square) | [Instabox](https://instabox.sh/) | ✓ |  | ✓ | – |
| ![](https://img.shields.io/badge/-%20-1c32ff?style=flat-square) | [Jog](https://usejog.com/) | ✓ |  |  | – |
| ![](https://img.shields.io/badge/-%20-cc33aa?style=flat-square) | [Latchkey](https://latchkey.dev/) | ✓ |  |  | – |
| ![](https://img.shields.io/badge/-%20-2f4b7c?style=flat-square) | [Luxor](https://luxor.ai/) | ✓ |  | ✓ | [SOC 2 in progress](https://luxor.ai/company/security) |
| ![](https://img.shields.io/badge/-%20-5f3dc4?style=flat-square) | [Monk CI](https://monkci.com/) | ✓ |  |  | [SOC 2 Type I · ISO 27001](https://monkci.com/docs/faq) |
| ![](https://img.shields.io/badge/-%20-d6336c?style=flat-square) | [Namespace](https://namespace.so/) | ✓ |  |  | [SOC 2 Type II](https://trust.namespace.so/) |
| ![](https://img.shields.io/badge/-%20-087f5b?style=flat-square) | [Run Cloud](https://run.cloud/) | ✓ |  |  | – |
| ![](https://img.shields.io/badge/-%20-c2255c?style=flat-square) | [RunJob](https://runjob.eu/) | ✓ |  |  | – |
| ![](https://img.shields.io/badge/-%20-e8590c?style=flat-square) | [Runloft](https://runloft.dev/) | ✓ |  |  | – |
| ![](https://img.shields.io/badge/-%20-20c997?style=flat-square) | [RunsOn](https://runs-on.com/) | ✓ | ✓ |  | – |
| ![](https://img.shields.io/badge/-%20-8f2d56?style=flat-square) | [StarSling](https://starsling.dev/) | ✓ |  |  | [SOC 2 in progress](https://docs.starsling.dev/security/compliance) |
| ![](https://img.shields.io/badge/-%20-b197fc?style=flat-square) | [Tuist](https://tuist.dev/) | ✓ |  | ✓ | – |
| ![](https://img.shields.io/badge/-%20-8c8c1a?style=flat-square) | [Ubicloud](https://www.ubicloud.com/) | ✓ | ✓ |  | [SOC 2 Type II](https://www.ubicloud.com/docs/security/overview) |
| ![](https://img.shields.io/badge/-%20-00a3a3?style=flat-square) | [WarpBuild](https://www.warpbuild.com/) | ✓ | ✓ | ✓ | [SOC 2 Type II](https://trust.warpbuild.com/) |
<!-- providers:end -->

Linux runners are 4 vCPU on Ubuntu 24.04. Macs don't share a common size, so
each provider runs its smallest Apple Silicon machine on macOS 26.

## What's measured

| Metric | How |
|---|---|
| **Queue** | Job created to runner picking it up |
| **Package install** | `apt-get update` + `sysbench fio build-essential`; `brew install sysbench fio` on macOS |
| **CPU** | `sysbench cpu`, 1 thread and all threads, after a 5 s warm-up (skipped on macOS, where Homebrew's sysbench is broken) |
| **Memory** | `sysbench memory` write bandwidth, all threads, each writing its own 256 MiB buffer so the data does not fit in the CPU caches |
| **Disk** | `fio` sequential read/write (1M), 4k random read/write IOPS, and 4k writes each followed by `fsync` (Linux only) |
| **Network** | Download a 1 GB [release asset](https://github.com/lockyer-labs/runnersbench/releases/tag/download-test) from GitHub over 4 connections, for 10 s or the whole file, so sustained limits show rather than bursts |
| **Cache** | Save and restore 1 GiB of incompressible data using `actions/cache` on GitHub Actions or `buildkite-agent cache` on Buildkite. RWX has no cache steps, so there it's one task's output layer: saving is its upload when the task ends, and restoring is setting it up under the task that uses it |
| **Plausible Docker build** | [Plausible Analytics](https://github.com/plausible/analytics)' production image at v3.2.2 (an Elixir release with npm-built assets) built from scratch with `docker buildx build`, then rebuilt after a one-line source edit in a second job on a fresh runner. The rebuild must reuse the Elixir dependencies layer; layers are kept by each provider's own Docker caching where it has one, and by `type=gha` otherwise. On RWX the rebuild is a second task that starts from the first one's preserved Docker data, and it may run on the same runner. The source download isn't timed (Linux only) |
| **Redis build** | `make -j$(nproc)` |
| **PostHog lint** | [PostHog](https://github.com/PostHog/posthog)'s CI lint at a fixed commit: `ruff check`, `ruff format --check` and `oxlint`, at the versions its lockfiles pin, on about 78,000 files. Downloading the source and tools isn't timed |
| **PostHog type check** | `ty check` on the same PostHog commit, at the version its lockfile pins (Linux only: it needs about 7 GB, which swaps on the smallest Macs). PostHog's dependencies aren't installed, so third-party imports stay unresolved; the errors that causes are counted but don't fail the run |
| **Zod tests** | [Zod](https://github.com/colinhacks/zod)'s `test` script at v4.6.7: Vitest runs about 8,300 tests and type-checks them with `tsc`, on Node 24 through [nub](https://github.com/nubjs/nub), the package manager Zod uses. Installing and building Zod isn't timed. A failing test fails the run |
| **CI total** | The Redis build, PostHog lint, PostHog type check and Zod tests as one job, plus the cold and cached Plausible Docker builds as two more jobs (Macs skip the type check and Docker), and their cost at list price with each provider's billing rounding applied to each job. Linux runners missing a Docker build get no total |

Plus the system details each runner reports: CPU model, memory, disk,
virtualization, kernel, location and network.

## How it works

```
setup ─▶ bench × runner × 3 ─▶ analyze ─▶ gh-pages
```

[`benchmark.yml`](.github/workflows/benchmark.yml) runs every runner daily, and on demand.
**setup** builds a matrix from [`providers.json`](providers.json); an
on-demand run skips runners that already have a result at the current
benchmark version unless `force` is set.
**bench** runs [`bench/run.py`](bench/run.py) on each runner. **analyze**
merges the results, adds queue times, rebuilds the [site](site/) from every
stored result and refreshes the provider table above.

The site is GitHub Pages behind Cloudflare. Cloudflare rules, set up by
[`scripts/cloudflare.py`](scripts/cloudflare.py), serve `index.md` (a copy of
`llms.txt`) at `/` and Markdown 404s to agents that ask for Markdown.

Each run's samples are also archived as measured in `results/runs/` on
`gh-pages`, and [`scripts/history.py`](scripts/history.py) turns the archive
into the site's History chart, comparing only runs measured the same way.

Run **Benchmark** from the Actions tab with `providers` (e.g. `depot,luxor`),
`platforms` (e.g. `x64,arm64`),
`repetitions` (default 3) and `force` (re-run runners that have results).

- **Re-run some benchmarks everywhere** with `benchmarks` (e.g. `download` or
  `disk,fsync`). Each runner that has results at the current version runs only
  those, and [`scripts/partial.py`](scripts/partial.py) replaces them in its
  stored samples, keeping the other benchmarks and queue times.
- **Bump [`bench/VERSION`](bench/VERSION)** when a change makes new numbers
  incomparable with stored ones; the next run re-benchmarks everything. When
  only one benchmark changed, re-running it with `benchmarks` is enough.
- **Prices and names** are read from `providers.json` at publish time, so
  fixing one needs no re-run.

## Adding a provider

Missing a provider? [Suggest it](https://github.com/lockyer-labs/runnersbench/issues/new?template=provider.yml). To add one yourself,
install its GitHub App on this repo's account, then add an entry to
`providers.json`:

```json
{
  "provider": "example",
  "name": "Example",
  "label": "example-4vcpu-ubuntu-2404",
  "arch": "x64",
  "price_per_minute": 0.008,
  "billing": {"increment_seconds": 60},
  "enabled": true,
  "pricing_source": "https://example.com/pricing"
}
```

- `label` is the `runs-on` value; `arch` is `x64` or `arm64`. Add
  `"os": "macos"` for Apple Silicon.
- `billing.increment_seconds` is `1` for per-second billing or `60` for
  per-minute rounded up. `minimum_seconds` and `grace_seconds` cover rules
  like Namespace's.
- `price_per_minute` may be `null`; `enabled: false` parks a runner.
- `docker_cache` picks a provider's own Docker layer caching (`blacksmith`,
  `depot`, `flamewill`, `namespace` or `groundbox`; the workflow has matching
  steps), and `docker_cache_url` points `type=gha` at a provider's own cache
  server. `depot_project` is the Depot project that holds the build cache.
- `"docker": false` skips the Docker build jobs for a runner with no Docker
  daemon.
- The top-level `compliance` object holds each provider's SOC 2 and ISO 27001
  status as stated on its own site, with a `source` link.
- The top-level `websites` object holds each provider's homepage, which the
  site and the provider table above link its name to.

<details>
<summary><strong>Buildkite setup</strong></summary>

Buildkite doesn't run GitHub Actions jobs, so entries with a `buildkite`
object are run by the `bench-buildkite` job through the Buildkite API
([`bench/buildkite.py`](bench/buildkite.py)), with queue time from Buildkite.

1. Create a cluster with a hosted Linux queue on the Medium AMD64 shape
   (4 vCPU, 16 GB), keyed to match `buildkite.queue` (`linux-medium`).
2. Create a pipeline named `runners` for this repo in that cluster with the
   step `buildkite-agent pipeline upload`, and turn off building on pushes and
   pull requests.
3. Save an API token with `read_builds`, `write_builds` and `read_artifacts`
   as the `BUILDKITE_API_TOKEN` Actions secret.

</details>

<details>
<summary><strong>CircleCI setup</strong></summary>

CircleCI doesn't run GitHub Actions jobs either, so entries with a `circleci`
object are run by the `bench-circleci` job through the CircleCI API
([`bench/circleci.py`](bench/circleci.py)), with queue time from CircleCI. The
job runs on a `machine` (VM) executor, so its disk and CPU numbers compare with
the other runners.

1. Connect this repo as a CircleCI project. Pushes and pull requests start no
   workflow, because [`.circleci/config.yml`](.circleci/config.yml) only runs
   when the API sets its `run_bench` parameter.
2. Set `circleci.project_slug` in `providers.json` (`gh/<org>/<repo>`, or
   `circleci/<org id>/<project id>` for a GitHub App project) and
   `circleci.resource_class` (`large` is 4 vCPU on Ubuntu 24.04). A GitHub App
   project also needs `circleci.definition_id`, the pipeline definition ID from
   Project Settings → Project Setup.
3. Save a personal API token as the `CIRCLECI_API_TOKEN` Actions secret.
4. Set `enabled` to `true`.

The API starts a pipeline on a branch, not a commit, so a run benchmarks the
branch's latest commit. The Docker builds aren't run on CircleCI yet.

</details>

<details>
<summary><strong>RWX setup</strong></summary>

RWX doesn't run GitHub Actions jobs either, so entries with an `rwx` object
are run by the `bench-rwx` job, which starts [`.rwx/bench.yml`](.rwx/bench.yml)
with the `rwx` CLI ([`bench/rwx.py`](bench/rwx.py)). Queue time is from the
benchmark task becoming ready to its script starting.

Create a [service account](https://www.rwx.com/docs/service-accounts) access
token that can start runs and read their results and artifacts, and save it as
the `RWX_ACCESS_TOKEN` Actions secret.

</details>

## Caveats

- Each day's three runs at one moment show the spread; the site's History chart
  shows changes over time.
- GitHub's `ubuntu-24.04` has 4 vCPUs only on public repos, where it's free;
  it's priced at the 4-core larger runner rate.
- Prices are list prices; check them against each provider's pricing page.
- A label no runner serves sits queued for up to 24 hours. Disable runners
  you lose access to.

## License

[MIT](LICENSE)
