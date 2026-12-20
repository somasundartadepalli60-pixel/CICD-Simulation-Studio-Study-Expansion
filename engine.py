"""Deterministic CI/CD planning and execution simulator. No commands are executed."""
from dataclasses import dataclass
import random
import math
import re

@dataclass(frozen=True)
class Stage:
    name: str
    duration: int
    failure: int = 0
    depends: tuple = ()

DEFAULT_STAGES = [
    {'name':'Checkout','duration':2,'failure':0,'depends':[]},
    {'name':'Build','duration':5,'failure':5,'depends':['Checkout']},
    {'name':'Unit tests','duration':4,'failure':8,'depends':['Build']},
    {'name':'Security scan','duration':3,'failure':4,'depends':['Build']},
    {'name':'Package','duration':2,'failure':0,'depends':['Unit tests','Security scan']},
    {'name':'Deploy','duration':4,'failure':5,'depends':['Package']},
    {'name':'Health check','duration':2,'failure':5,'depends':['Deploy']}
]
DEFAULTS = dict(workers=2,retries=1,seed=42,strategy='canary',instances=6,
                health_failure=5,rollback=True,approval=True)

def integer(value,lo,hi):
    return type(value) is int and lo<=value<=hi

def validate(data):
    if not isinstance(data,dict) or set(data)-set(DEFAULTS)-{'stages'}:
        raise ValueError('Unknown configuration key')
    c=DEFAULTS|data
    for key,lo,hi in [('workers',1,8),('retries',0,3),('seed',0,2147483647),('instances',1,30),('health_failure',0,100)]:
        if not integer(c[key],lo,hi): raise ValueError(f'Invalid {key}')
    if c['strategy'] not in ('rolling','blue-green','canary'):
        raise ValueError('Unknown deployment strategy')
    if any(type(c[k]) is not bool for k in ('rollback','approval')):
        raise ValueError('Rollback and approval must be boolean')
    raw=c.get('stages',DEFAULT_STAGES)
    if not isinstance(raw,list) or not 1<=len(raw)<=40:
        raise ValueError('Provide 1–40 stages')
    stages={}
    for row in raw:
        if not isinstance(row,dict) or set(row)-{'name','duration','failure','depends'}:
            raise ValueError('Invalid stage')
        name=row.get('name')
        if not isinstance(name,str) or not re.fullmatch(r'[A-Za-z0-9 _-]{1,40}',name) or name in stages:
            raise ValueError('Stage names must be unique, 1–40 safe characters')
        duration=row.get('duration')
        failure=row.get('failure',0)
        depends=row.get('depends',[])
        if not integer(duration,1,60) or not integer(failure,0,100):
            raise ValueError('Invalid stage duration or failure probability')
        if not isinstance(depends,list) or any(not isinstance(x,str) for x in depends) or len(set(depends))!=len(depends):
            raise ValueError('Invalid dependencies')
        stages[name]=Stage(name,duration,failure,tuple(depends))
    for stage in stages.values():
        if any(x not in stages or x==stage.name for x in stage.depends):
            raise ValueError('Unknown or self dependency')
    remaining=set(stages); visited=set()
    while remaining:
        ready={x for x in remaining if set(stages[x].depends)<=visited}
        if not ready: raise ValueError('Dependency cycle detected')
        visited|=ready; remaining-=ready
    c['stages']=[dict(name=s.name,duration=s.duration,failure=s.failure,depends=list(s.depends)) for s in stages.values()]
    return c,stages

def rollout(c,rng,start):
    """Model progressive exposure, health checks and optional restoration."""
    n=c['instances']
    if c['strategy']=='blue-green':
        batches=[n]
    elif c['strategy']=='canary':
        first=max(1,math.ceil(n*.1))
        batches=[first]+([n-first] if n>first else [])
    else:
        batches=[1]*n
    changed=0; events=[]; clock=start
    for size in batches:
        clock+=1
        healthy=rng.randrange(100)>=c['health_failure']
        # Blue-green candidates are checked before switching traffic.
        if c['strategy']!='blue-green' or healthy:
            changed+=size
        events.append(dict(tick=clock,batch=size,new_instances=changed,healthy=healthy,
                           action='health passed' if healthy else 'health failed'))
        if not healthy:
            if c['rollback']:
                clock+=1; changed=0
                events.append(dict(tick=clock,batch=0,new_instances=0,healthy=True,action='rollback to previous version'))
                return dict(status='rolled back',new_instances=0,old_instances=n,events=events,end=clock)
            return dict(status='failed',new_instances=changed,old_instances=n-changed,events=events,end=clock)
    return dict(status='deployed',new_instances=n,old_instances=0,events=events,end=clock)

def simulate(data):
    c,stages=validate(data)
    rng=random.Random(c['seed'])
    states={name:'pending' for name in stages}
    attempts={name:0 for name in stages}
    running={}; timeline=[]; events=[]; tick=0; busy=0
    while any(s in ('pending','running') for s in states.values()):
        for name,s in stages.items():
            if states[name]=='pending' and any(states[d] in ('failed','skipped') for d in s.depends):
                states[name]='skipped'; events.append(dict(tick=tick,stage=name,action='skipped'))
        for name,s in stages.items():
            if len(running)>=c['workers']: break
            if states[name]=='pending' and all(states[d]=='passed' for d in s.depends):
                attempts[name]+=1; states[name]='running'
                running[name]=(tick,tick+s.duration)
                events.append(dict(tick=tick,stage=name,action='start'))
        if not running:
            continue
        next_tick=min(end for start,end in running.values())
        busy+=(next_tick-tick)*len(running)
        tick=next_tick
        for name,(start,end) in list(running.items()):
            if end!=tick: continue
            del running[name]
            failed=rng.randrange(100)<stages[name].failure
            status='retry' if failed and attempts[name]<=c['retries'] else 'failed' if failed else 'passed'
            states[name]='pending' if status=='retry' else status
            timeline.append(dict(stage=name,start=start,end=end,attempt=attempts[name],status=status))
            events.append(dict(tick=tick,stage=name,action=status))
    pipeline_passed=all(s=='passed' for s in states.values())
    deployment=dict(status='not started',old_instances=c['instances'],new_instances=0,events=[],end=tick)
    if pipeline_passed:
        if c['approval']: deployment=rollout(c,rng,tick)
        else: deployment['status']='awaiting approval'
    return dict(config=c,states=states,attempts=attempts,timeline=timeline,events=events,
                pipeline_passed=pipeline_passed,pipeline_ticks=tick,total_ticks=deployment['end'],
                worker_utilization=round(100*busy/(tick*c['workers']),2) if tick else 0,
                retry_count=sum(max(0,x-1) for x in attempts.values()),deployment=deployment,
                recommendations=recommend(states,deployment,c))

def recommend(states,deployment,c):
    tips=[]
    if 'failed' in states.values(): tips.append('Review failed stages and their dependencies before retrying.')
    if 'skipped' in states.values(): tips.append('Downstream stages were skipped because a prerequisite failed.')
    if deployment['status']=='rolled back': tips.append('Health gate failed; previous version restored in the model.')
    if deployment['status']=='awaiting approval': tips.append('Enable the approval gate to simulate a release.')
    if c['workers']==1: tips.append('Compare parallel execution with more workers.')
    return tips or ['Pipeline and release checks completed without a modeled failure.']

def compare(data):
    c,_=validate(data)
    return [dict(name=s,result=simulate(c|{'strategy':s})) for s in ('rolling','blue-green','canary')]
