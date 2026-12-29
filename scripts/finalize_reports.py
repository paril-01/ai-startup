"""Regenerate only record-derived packet tables into a new directory."""
import argparse
import json
from pathlib import Path
from repo_memory.reporting import regenerate,regenerate_packet
from repo_memory.inputs import digest

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--run-id',required=True)
    parser.add_argument('--output',required=True,type=Path)
    parser.add_argument('--tables-only',action='store_true')
    args=parser.parse_args()
    if any(s in args.run_id for s in ['..','/','\\']):raise ValueError('Invalid run ID')
    root=Path.cwd()
    generate=regenerate if args.tables_only else regenerate_packet
    files=generate(root,root/'.dist/prompt01'/args.run_id,args.output)
    print(json.dumps({name:digest(data) for name,data in files.items()},indent=2))

if __name__=='__main__':main()
