# EvalForge

A dependency-free Python evaluation harness for curated software-engineering tasks. It compares trusted reference solutions and deliberately incorrect implementations against deterministic test cases, producing searchable HTML and JSON evidence. Intended as a portfolio MVP for code evaluation, not a complete reinforcement-learning environment.

## Quick start (Python 3.11+)

```bash
python -m evalforge --out output
python -m unittest discover -s tests -v
```

Open `output/index.html`. A generated example is in `demo/`. The CLI exits nonzero when a reference fails or a curated mutant survives.

## Problem

Code that looks plausible or compiles can violate requirements. Evaluation needs concrete contracts, independent expected outputs, edge cases, repeatable execution and evidence of whether a verifier actually rejects wrong implementations.

## Task bank

| Task | Contract | Incorrect alternatives |
| --- | --- | --- |
| Integer ledger | Signed integer minor-unit sum | Ignore refunds; return zero |
| HTTP retry policy | Bounded retries, distinguish permanent errors | Retry permanent errors; ignore budget |
| Event deduplication | First payload wins; preserve arrival order | Last write wins; sort IDs |

Retry policy is a deterministic simulation, not an HTTP client. The harness uses only predefined trusted functions. It does not execute arbitrary uploaded code, provide a sandbox, make network requests, or train models.

## Architecture

```mermaid
flowchart LR
 A[Task and contract] --> D[Evaluator]
 B[Reference implementation] --> D
 C[Curated mutants] --> D
 E[Independent expected outputs] --> D
 D --> F[Case-level results]
 F --> G[JSON evidence]
 F --> H[Searchable HTML report]
```

- `tasks.py`: task specs, explicit fixtures, reference implementations, deliberately broken alternatives.
- `engine.py`: deep copies each fixture, compares result type and value, records exceptions as failed cases, calculates curated mutation score.
- `report.py`: escaped HTML and JSON reports, atomically replaced per file.
- `tests/`: verifies references, rejection of mutants, repeatability, input isolation, exception behavior, type checking and escaping.

A mutation score of 100% here means all six curated wrong implementations were rejected. It does not prove general correctness, security or full mutation coverage. Type checking at the top level does not enforce nested types. Expected outputs are hand-authored fixtures, not calculated from the same candidate under test.

## Docker and CI

```bash
docker build -t evalforge .
docker run --rm evalforge
```

For persistent output mount a writable directory owned by UID 10001 at `/app/output`. GitHub Actions configuration runs unit tests on Python 3.11–3.13. Docker and remote CI have not been executed in the authoring environment.

## Demo results

3/3 trusted references passed, 6/6 curated mutants rejected, 100% curated mutation score. Eight unit tests passed locally at initial build. The 14 task fixtures are run against three implementations per task (42 case results). Reproduce the runs before relying on the results.

## Next steps and security boundaries

Add property-based tests, more diverse mutants, hidden independent fixtures and task manifests. Before accepting untrusted code, design a separate hardened execution service with resource limits, no secrets, network isolation, disposable environments, timeouts and restricted filesystem access. Docker alone is not sufficient as a hostile-code sandbox. No untrusted execution is enabled in this MVP.

## Interview defense

Explain why expected outputs are independent, how a weak verifier can pass incorrect solutions, why tests should avoid real network calls, how exceptions are recorded, why inputs are copied, and what would be needed for safe untrusted execution. This project was initially generated with AI assistance; personally review and extend it before claiming ownership of particular engineering decisions.
