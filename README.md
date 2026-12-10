# EvalForge

EvalForge runs repeatable regression checks against trusted Python functions. It compares a reference implementation and intentionally incorrect variants against the same explicit test cases, then writes an HTML report for review and JSON for CI. Use it to test whether your fixtures catch known failure modes before relying on them as a gate.

## Install

Requires Python 3.11 or later. EvalForge has no runtime dependencies.

Install the versioned wheel with [pipx](https://pipx.pypa.io/):

```bash
pipx install https://github.com/CWDOM/EvalForge/releases/download/v0.1.0/cwdom_evalforge-0.1.0-py3-none-any.whl
```

Other versions and release files are available on [GitHub Releases](https://github.com/CWDOM/EvalForge/releases). To install from a checkout, run `python -m pip install .` from the repository root, preferably in a virtual environment.

## Run from the command line

```bash
evalforge --out output
```

The installed command runs the bundled task suite. `python -m evalforge --out output` runs the same suite directly from a source checkout. The output directory defaults to `output`; use a different directory for each run if you need to retain past results.

- **`output/index.html`**: Open locally in a browser and filter by task, candidate, case, or value.
- **`output/report.json`**: Read `summary` for reference and mutant counts, and `rows` for each case's expected and observed value.
- **Exit codes**: `0` means all references passed and every deliberately incorrect variant was caught. `1` means the gate failed or the command could not finish; check the generated report or stderr. Invalid CLI arguments exit `2`.

A deliberately incorrect variant (a *mutant*) is caught when it fails at least one case. Failures on mutants are therefore expected. The reported mutation score is the share of the supplied mutants that were caught. It is not a measure of coverage across all possible faults.

## Bundled tasks

| Task | Expected behavior | Example bugs the cases catch |
| --- | --- | --- |
| Integer ledger | Sum signed amounts in integer minor units. | Ignoring refunds or returning a constant. |
| HTTP retry policy | Classify a fixed sequence of results with a bounded retry budget. | Retrying permanent errors or exceeding the attempt limit. |
| Event deduplication | Keep the first payload for each ID in first-seen order. | Keeping the last payload or sorting by event ID. |

The retry task is a simulation: no HTTP requests are sent. The checked-in [sample report](demo/report.json) contains 42 case results across three reference functions and six incorrect variants.

## Evaluate your own trusted functions

Use the Python API for your own regression checks. Define cases with independently chosen expected results; include both normal and edge inputs. Add one wrong variant per failure mode you want to catch. Register trusted functions in a separate script as shown below, or add a task to `TASKS` in `evalforge/tasks.py` in your own checkout to include it in the CLI suite.

```python
from pathlib import Path

from evalforge.engine import evaluate
from evalforge.report import write_report
from evalforge.tasks import Case, Task


def count_active(flags):
    return sum(flag is True for flag in flags)


def count_all(flags):
    return len(flags)


task = Task(
    name="active-count",
    description="Count only explicit True flags.",
    cases=(
        Case("empty", ([],), 0),
        Case("mixed flags", ([False, True, False],), 1),
    ),
    reference=count_active,
    mutants={"counts_inactive_flags": count_all},
)

report = evaluate((task,))
write_report(Path("active-count-report"), "Active flag regression checks", **report)
summary = report["summary"]
raise SystemExit(int(
    summary["references_passing"] != summary["tasks"]
    or summary["mutants_rejected"] != summary["mutants_total"]
))
```

Each candidate gets a deep copy of the fixture arguments. The evaluator checks top-level result type and equality, and records exceptions as failed cases. If you need strict nested type checks, express those as explicit assertions in your task or add a comparator. Reports replace each output file atomically; the two files are not published as a single transaction.

## Operating limits

EvalForge executes trusted code in the current Python process. It does not load arbitrary submissions, sandbox code, enforce timeouts, or prevent side effects from functions you add. Use pure, deterministic functions and do not run unknown code or use fixtures containing secrets: reports include expected and observed values and may also include exception messages. Run CI jobs with a new output directory and save the report as a CI artifact if you need to compare historical results.

## Develop and verify

From a source checkout:

```bash
python -m unittest discover -s tests -v
python -m evalforge --out output
```

The bundled Dockerfile is an optional way to run the same commands in a container. Build with `docker build -t evalforge .` and run with `docker run --rm evalforge`. To keep reports, mount a directory writable by container UID 10001 at `/app/output`. The container is not an isolation boundary for untrusted submissions.
