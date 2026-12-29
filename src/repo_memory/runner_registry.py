"""Capability registration; no execution adapter before Prompt 06."""
from .records import record
from .historical import utc

def register(store):
    existing=store.registered('capabilities')
    if 'gpt' in existing:return store.load(existing['gpt'],'capability')
    value=record('capability',runner_id='gpt',available=False,scope='GPT repairs',
        reason='No independently qualified provider/action runner; Prompt 06 not implemented',observed_utc=utc())
    ref=store.put_record(value);store.bind('capabilities','gpt',ref)
    return value

def require_gpt_runner():
    raise ValueError('GPT runner is unavailable and unqualified until Prompt 06')
