"""Closed executable evidence language and identical structured operations."""
import ast
import json
from .workspace import Workspace, Conflict

class Language:
    def __init__(self, workspace: Workspace):
        self.workspace = workspace
        self.snapshot = workspace.snapshot()
        self.bindings = {}
        self.trace = []

    def tool(self, operation: str, arguments: dict):
        if not self.workspace.current(self.snapshot):
            raise Conflict('Snapshot no longer current')
        if operation == 'resolve':
            if set(arguments) != {'qualified'} or not isinstance(arguments['qualified'], str):
                raise ValueError('resolve requires qualified string')
            matches = [s for s in self.snapshot['symbols'] if s['qualified'] == arguments['qualified'] or s['id'] == arguments['qualified']]
            if len(matches) != 1:
                raise ValueError('Missing or ambiguous binding')
            result = {'snapshot': self.snapshot['id'], 'binding': matches[0]}
        elif operation in {'exact', 'dependencies', 'callers'}:
            if set(arguments) != {'binding'}:
                raise ValueError('Expected binding')
            item = arguments['binding']
            if not isinstance(item, dict) or item.get('snapshot') != self.snapshot['id'] or item.get('binding') not in self.snapshot['symbols']:
                raise Conflict('Mixed or forged binding')
            if operation == 'exact':
                result = self.workspace.exact(self.snapshot, item['binding'])
            else:
                path = item['binding']['path']
                result = {'snapshot': self.snapshot['id'], 'complete': 'unknown',
                    'relations': [e for e in self.snapshot['edges'] if e['from' if operation == 'dependencies' else 'to'] == path],
                    'quality': 'static_import_candidates_only' if operation == 'dependencies' else 'unknown_runtime_callers',
                    'unresolved': self.snapshot['unknown']}
        elif operation == 'current':
            if set(arguments) != {'evidence'} or not isinstance(arguments['evidence'],dict):
                raise ValueError('Expected evidence')
            if not any(event['result']==arguments['evidence'] for event in self.trace):
                raise ValueError('Unobserved or altered evidence')
            result = 'proven' if arguments['evidence'].get('snapshot') == self.snapshot['id'] else 'false'
        elif operation == 'complete':
            if set(arguments) != {'evidence'} or not isinstance(arguments['evidence'],dict):
                raise ValueError('Expected evidence')
            if not any(event['result']==arguments['evidence'] for event in self.trace):
                raise ValueError('Unobserved or altered evidence')
            result = arguments['evidence'].get('complete', 'unknown')
        elif operation == 'propose':
            required = {'path', 'preimage', 'replacement_hex', 'action_id', 'preserving_user_edits'}
            if set(arguments) != required or not isinstance(arguments['preserving_user_edits'], list):
                raise ValueError('Proposal requires explicit protected intervals')
            result = self.workspace.propose(self.snapshot, arguments['path'], arguments['preimage'], arguments['replacement_hex'], arguments['action_id'], arguments['preserving_user_edits'])
        elif operation == 'check':
            if set(arguments) != {'proposal'} or arguments['proposal'].get('snapshot') != self.snapshot['id']:
                raise Conflict('Missing current staged proposal')
            proposal = arguments['proposal']
            # Real syntax verification of the proposed overlay. Behavioral suites require isolated evaluator.
            if proposal['path'].endswith('.py'):
                compile(bytes.fromhex(proposal['replacement_hex']), proposal['path'], 'exec')
            result = {'syntax': 'pass', 'behavior': 'unknown', 'publication': 'review_only'}
        else:
            raise ValueError('Unknown operation')
        self.trace.append({'operation': operation, 'arguments': arguments, 'result': result, 'snapshot': self.snapshot['id']})
        return result

    def call(self, text: str):
        node = ast.parse(text, mode='eval').body
        if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Name) or node.args:
            raise ValueError('Calls require keyword arguments; no arbitrary execution')
        def value(v):
            if isinstance(v, ast.Name):
                if v.id not in self.bindings:
                    raise ValueError('Unbound name')
                return self.bindings[v.id]
            return ast.literal_eval(v)
        if any(k.arg is None for k in node.keywords) or len({k.arg for k in node.keywords}) != len(node.keywords):
            raise ValueError('Duplicate or expanded argument')
        return self.tool(node.func.id, {k.arg: value(k.value) for k in node.keywords})

    def execute(self, source: str) -> dict:
        lines = source.splitlines()
        if not lines or lines[0].strip() != 'at workspace.current':
            raise ValueError('Program must bind current snapshot')
        shown = []
        for number, line in enumerate(lines[1:], 2):
            line = line.strip()
            try:
                if line.startswith('let '):
                    name, expression = line[4:].split('=', 1)
                    name = name.strip()
                    if not name.isidentifier() or name in self.bindings:
                        raise ValueError('Duplicate or invalid name')
                    self.bindings[name] = self.call(expression.strip())
                elif line.startswith('show '):
                    shown.append(self.call(line[5:]))
                elif line.startswith('require '):
                    if self.call(line[8:]) != 'proven':
                        raise Conflict('Guard false or unknown')
                elif line.startswith('propose '):
                    self.bindings['proposal'] = self.call('propose(' + line[8:] + ')')
                elif line == 'check proposal':
                    shown.append(self.tool('check', {'proposal': self.bindings['proposal']}))
                elif line:
                    raise ValueError('Unknown statement')
            except (ValueError, SyntaxError, TypeError, KeyError) as exc:
                raise ValueError(f'Line {number}: {exc}') from exc
        return {'snapshot': self.snapshot['id'], 'shown': shown, 'trace': self.trace}
