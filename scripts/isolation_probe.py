"""Runs ONLY inside the isolated runtime. No credentials read."""
import json
import os
from pathlib import Path
import socket
import sys

denied=['/home','/root','/mnt/c','/mnt/e','/var/run/docker.sock','/run/WSL','/evaluator','/research']
observed={p:not Path(p).exists() for p in denied}
try:
    socket.create_connection(('1.1.1.1',443),timeout=2)
except OSError:
    network_blocked=True
else:
    network_blocked=False
result={'filesystem_absence_checks':observed,'outbound_network_blocked':network_blocked,
    'python':sys.version,'pid':os.getpid(),'home':os.environ.get('HOME'),
    'process_namespace_pids':sorted(p.name for p in Path('/proc').iterdir() if p.name.isdecimal())}
print(json.dumps(result))
if not all(observed.values()) or not network_blocked:raise SystemExit(1)
