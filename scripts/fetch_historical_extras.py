"""Fetch only pinned Django data needed by reviewed historical quick checks."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.dist/archive/src'))
from common import extras
list(extras('django',True))
print('Pinned Django input Git objects verified')
