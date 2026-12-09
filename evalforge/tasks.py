"""Curated trusted implementations. No arbitrary code loading or execution."""
from dataclasses import dataclass
from typing import Callable

@dataclass(frozen=True)
class Case:
    name: str
    args: tuple
    expected: object

@dataclass(frozen=True)
class Task:
    name: str
    description: str
    cases: tuple[Case, ...]
    reference: Callable
    mutants: dict[str, Callable]

def net_balance(amounts):
    return sum(amounts)
def ignores_refunds(amounts):
    return sum(x for x in amounts if x>=0)
def hardcoded_balance(amounts):
    return 0

def retry_plan(statuses, max_attempts):
    if max_attempts < 1:
        raise ValueError('max_attempts must be positive')
    for i, status in enumerate(statuses[:max_attempts], start=1):
        if 200 <= status < 300:
            return ('success',i)
        if status not in (429, 500, 502, 503, 504):
            return ('permanent_failure',i)
    return ('exhausted', min(len(statuses),max_attempts))
def retries_everything(statuses, max_attempts):
    for i, status in enumerate(statuses[:max_attempts],start=1):
        if 200<=status<300: return ('success',i)
    return ('exhausted',min(len(statuses),max_attempts))
def unlimited_retries(statuses, max_attempts):
    return retry_plan(statuses,max(1,len(statuses)))

def deduplicate_events(events):
    seen=set(); result=[]
    for key, value in events:
        if key not in seen:
            seen.add(key); result.append((key,value))
    return result

def last_wins(events):
    return list(dict(events).items())
def sorts_ids(events):
    return sorted(deduplicate_events(events))

TASKS=(
    Task('integer-ledger','Return the signed sum of integer minor-unit amounts; empty input returns zero.',(
        Case('empty',([],),0), Case('credits',([4,6],),10), Case('refund',([100,-25],),75), Case('negative',([-9],),-9), Case('large integer',([10**18,1],),10**18+1)),net_balance,{'ignores_refunds':ignores_refunds,'hardcoded_zero':hardcoded_balance}),
    Task('retry-policy','Simulate HTTP retry classification without network requests. Stop on success or permanent error; retry only 429/500/502/503/504 within the attempt budget.',(
        Case('recover',([429,503,200],3),('success',3)),Case('unauthorized',([401,200],3),('permanent_failure',1)),Case('budget',([429,429,200],2),('exhausted',2)),Case('no responses',([],2),('exhausted',0)),Case('not found',([404],1),('permanent_failure',1))),retry_plan,{'retry_permanent_errors':retries_everything,'ignore_attempt_budget':unlimited_retries}),
    Task('event-deduplication','Keep the first payload for each event ID and preserve first-seen order.',(
        Case('empty',([],),[]),Case('duplicate',([('a',1),('a',2)],),[('a',1)]),Case('order',([('z',1),('a',2)],),[('z',1),('a',2)]),Case('mixed',([('b',4),('c',5),('b',6)],),[('b',4),('c',5)])),deduplicate_events,{'last_write_wins':last_wins,'sort_ids':sorts_ids})
)
