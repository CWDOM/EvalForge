from copy import deepcopy
from .tasks import TASKS

def strict_equal(actual, expected):
    """Compare nested outputs without implicit numeric type coercion."""
    if type(actual) is not type(expected):
        return False
    if isinstance(expected, (list, tuple)):
        return len(actual) == len(expected) and all(
            strict_equal(a, e) for a, e in zip(actual, expected))
    if isinstance(expected, dict):
        return len(actual) == len(expected) and all(
            any(strict_equal(ak, ek) and strict_equal(av, ev)
                for ak, av in actual.items())
            for ek, ev in expected.items())
    if isinstance(expected, (set, frozenset)):
        return len(actual) == len(expected) and all(
            any(strict_equal(a, e) for a in actual) for e in expected)
    return actual == expected


def check_cases(candidate, cases):
    cases = tuple(cases)
    if not cases:
        raise ValueError("a verifier must contain at least one case")
    rows=[]
    for case in cases:
        try:
            actual=candidate(*deepcopy(case.args))
            passed=strict_equal(actual, case.expected)
            detail=repr(actual)
        except Exception as exc:
            passed=False
            detail=f'{type(exc).__name__}: {exc}'
        rows.append({'case':case.name,'expected':repr(case.expected),'actual':detail,'passed':passed})
    return rows

def evaluate(tasks=TASKS):
    tasks = tuple(tasks)
    if not tasks:
        raise ValueError("at least one evaluation task is required")
    rows=[]
    references_ok=0
    mutants_total=0
    mutants_rejected=0
    for task in tasks:
        checks=check_cases(task.reference,task.cases)
        reference_ok=all(r['passed'] for r in checks)
        references_ok+=reference_ok
        for name, candidate in [('reference',task.reference),*task.mutants.items()]:
            results=checks if name=='reference' else check_cases(candidate,task.cases)
            passed=all(r['passed'] for r in results)
            if name!='reference':
                mutants_total+=1
                mutants_rejected+=not passed
            for row in results:
                rows.append({'task':task.name,'candidate':name,**row})
    return {'summary':{'tasks':len(tasks),'references_passing':references_ok,'mutants_rejected':mutants_rejected,'mutants_total':mutants_total,'mutation_score':f'{100*mutants_rejected/mutants_total:.1f}%' if mutants_total else 'N/A'},'rows':rows,'metadata':{'execution':'Trusted built-in functions only; no untrusted submissions','method':'Deterministic example-based checks, isolated inputs via deepcopy','limitations':'Curated mutants are not exhaustive; a passing candidate is not proof of general correctness. No sandbox or RL training.'}}
