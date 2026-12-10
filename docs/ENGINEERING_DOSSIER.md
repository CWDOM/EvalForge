# Engineering design and verification

## Architecture and contracts
tasks.py defines immutable Case(name,args,expected) and Task(name,description,cases,reference,mutants). engine.py:check_cases copies inputs, invokes trusted candidates, compares against independent fixtures and records exceptions. evaluate aggregates reference and mutant results. __main__.py writes JSON/HTML through report.py and exits nonzero when references fail or mutants survive. The report filter is browser-local presentation state. No backend API, database or arbitrary-code sandbox exists.

## Concrete regression and decision
Python treats True == 1 and False == 0. A top-level type guard still accepted nested structures such as {"items":[True,(False,)]} against {"items":[1,(0,)]}. strict_equal recursively checks types and values, including dictionary keys. Empty suites now raise rather than reporting vacuous success. Tests cover both false-positive examples, correct nested output, and empty cases/tasks. This is a defect found in the current source, not a historical production incident.

## Trade-offs and security
Deepcopy prevents shared mutable fixture contamination, not process isolation. Sequences compare in linear time; dict/set comparison is worst-case quadratic. Candidate runtime is additional. For large outputs prefer a typed canonical schema. Curated mutants are not exhaustive and passing does not prove correctness. Untrusted code must not be loaded: future isolation would require resource limits, timeouts, restricted filesystem, no secrets/network, and a separate worker.

## Verification and delivery
Run python -m unittest discover -s tests -v and python -m evalforge --out output. Baseline demo contains three reference tasks and six curated mutants across 42 evaluations. GitHub Actions and Dockerfile define reproducible entry points; check actual Actions results for this revision. No customer deployment or RL training infrastructure is claimed.

## Interview questions
- Why independent fixtures? Avoid circular verification using the reference as oracle.
- How do you reject hardcoded answers? Diverse edge cases and curated defective candidates, not a complete proof.
- Why recursive type checks? Avoid nested boolean/integer coercion.
- How are state and persistence handled? In-memory evaluation, local JSON/HTML artifacts.
- How would you run hostile code? A hardened isolated worker; not currently implemented.
