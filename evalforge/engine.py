from copy import deepcopy
from .tasks import TASKS

def check_cases(candidate, cases):
    rows=[]
    for case in cases:
        try:
            actual=candidate(*deepcopy(case.args))
            passed=type(actual) is type(case.expected) and actual==case.expected
            detail=repr(actual)
        except Exception as exc:
            passed=False
            detail=f'{type(exc).__name__}: {exc}'
        rows.append({'case':case.name,'expected':repr(case.expected),'actual':detail,'passed':passed})
    return rows

def evaluate(tasks=TASKS):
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
