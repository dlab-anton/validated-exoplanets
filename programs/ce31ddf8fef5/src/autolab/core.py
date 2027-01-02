"""Offline comparison kernel. The project supplies facts, estimators and independent checks."""
from hashlib import sha256
import json
import math
import os
import sqlite3


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def digest(value):
    return sha256(encode(value)).hexdigest()


def cell(value, unit, low=None, high=None, locator=None):
    return dict(value=value, unit=unit, low=value if low is None else low,
                high=value if high is None else high, locator=locator)


# Strict comparisons and rounding semantics from Autolab-shift-questions/replay.py.
def strict(left, right):
    need(left['unit'] == right['unit'] and left['unit'], 'different or absent units')
    for x in (left, right):
        need(all(type(x[k]) in (float, int) and math.isfinite(x[k])
                 for k in ('low', 'value', 'high')) and x['low'] <= x['value'] <= x['high'],
             'invalid bounds')
    if left['high'] < right['low']:
        return True
    if left['low'] > right['high'] or left['low'] == left['high'] == right['low'] == right['high']:
        return False
    return None


def comparisons(spec):
    """Expand only declared comparisons. Display labels have no decision authority."""
    result = {}
    for entry in spec['questions']:
        key = entry['id']
        need(key not in result, 'duplicate question')
        tests = sorted(pair for clause in entry.get('all', []) for pair in spec['clauses'][clause])
        need(bool(tests) != bool(entry.get('needs')) and
             len(set(map(tuple, tests))) == len(tests) and all(len(p)==2 for p in tests),
             'invalid comparison inventory')
        result[key] = dict(scope=entry['scope'], tests=tests, need=entry.get('needs'))
    return result


class Session:
    """In-process fact reuse. Each attempt has its own accounting. No reusable approvals."""
    def __init__(self):
        self.identity = os.urandom(16).hex()
        self.history = []
        self._facts = {}

    def evaluate(self, route, project, build):
        attempts, used, answers = [], {}, {}
        run = dict(session=self.identity, sequence=len(self.history)+1, route=route, build=build,
                   attempts=attempts, measurements=used, answers=answers, authority=None, release_credit=0)
        self.history.append(run)
        # Freeze the actual question and source inventory before any values are returned.
        plan = json.loads(encode(project.plan()))
        need(plan and project.subject, 'empty question set or subject')
        run.update(subject=project.subject, plan=plan)
        for label, declared in plan.items():
            spec = dict(route=route, subject=project.subject, **declared)
            row = dict(scope=spec['scope'], status='OPEN', outcome=None, uses={}, tests=[])
            answers[label] = row
            try:
                inputs = spec['inputs']
                need(inputs and all(inputs.values()), 'missing measurement bindings')
                ids = {k:digest([route, project.subject, build, k, v]) for k,v in inputs.items()}
                row['question'] = digest([spec, ids])
                row['depends'] = ids
                if spec.get('need'):
                    need(not spec['tests'], 'ambiguous unresolved scope')
                    row['reason'] = spec['need']
                    continue
                tests = spec['tests']
                limits = spec['limits']
                required = {f for pair in tests for f in pair}
                need(tests and set(limits) < required, 'empty test or unrelated constraint')
                fields = dict(limits)
                for bundle, address in ids.items():
                    event = dict(question=label, action='reuse' if address in self._facts else 'measure',
                                 input=address, completed=False)
                    attempts.append(event)
                    if address not in self._facts:
                        data = project.measure(bundle)
                        need(set(data)=={'source','fields'} and data['source'], 'incomplete result')
                        self._facts[address] = encode(dict(input=address, **data))
                    fact = json.loads(self._facts[address])
                    stamp = digest(fact)
                    need(fact['input']==address, 'unbound fact')
                    active = required.intersection(fact['fields'])
                    need(active and active.isdisjoint(fields), 'unused or ambiguous measurement')
                    used[stamp] = fact
                    for f in active:
                        need(fact['fields'][f]['locator'], 'missing source location')
                        fields[f] = fact['fields'][f]
                        row['uses'][f] = stamp
                    event.update(completed=True, measurement=stamp)
                need(required==fields.keys(), 'missing operand')
                evaluated = [dict(left=x, right=y, below=strict(fields[x],fields[y])) for x,y in tests]
                flags = [t['below'] for t in evaluated]
                answer = False if False in flags else True if all(flags) else None
                event = dict(question=label, action='challenge', completed=False)
                attempts.append(event)
                # The second calculation receives only the question label, never the first answer.
                values, locations, verdict = project.challenge(label)
                need(values.keys()==row['uses'].keys() and locations==
                     {k:fields[k]['locator'] for k in row['uses']}, 'different source assignment')
                need(all(type(v) in (int,float) and math.isfinite(v) and
                         abs(fields[k]['value']-v) <= project.tolerance for k,v in values.items()),
                     'different measurement')
                need(verdict is answer, 'independent decision disagrees')
                check = digest([row['question'], values, locations, verdict])
                event.update(completed=True, review=check)
                row.update(tests=evaluated, limits=limits, outcome=answer, review=check)
                if answer is None:
                    row['reason'] = 'overlapping rounding bounds'
                else:
                    row.update(status='CHECKED',proof=digest([row['question'],row['uses'],evaluated,answer,check]))
            except (ValueError, KeyError, TypeError, OSError, ArithmeticError, sqlite3.Error) as exc:
                row.update(status='HOLD', reason=str(exc))
        return run
