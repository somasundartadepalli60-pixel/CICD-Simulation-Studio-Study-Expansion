from study.mode import Mode,factor,target
from engine import simulate,DEFAULTS,DEFAULT_STAGES

def metrics(result):
    return {**result,'pipeline_passed':int(result['pipeline_passed']),
            'rolled_back':int(result['deployment']['status']=='rolled back'),
            'release_completed':int(result['deployment']['status'] in ('success','deployed','completed')),
            'failed_stages':sum(s=='failed' for s in result['states'].values()),
            'skipped_stages':sum(s=='skipped' for s in result['states'].values())}
MODES={'pipeline':Mode('Pipeline and deployment',simulate,metrics,
       ('pipeline_ticks','total_ticks','worker_utilization','retry_count','pipeline_passed',
        'rolled_back','failed_stages','skipped_stages'),
       DEFAULTS|{'stages':DEFAULT_STAGES},(factor('/workers',1,2,4),factor('/strategy','rolling','blue-green','canary')),
       (target('pipeline_passed','min',1),target('total_ticks','max',50)))}
