"""Validate a local public snapshot, a pilot event, or a vendor's test responses."""
import argparse
from datetime import date
import json
from pathlib import Path
import unicodedata

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
FORMATS = FormatChecker()
COLLECTIONS = ('areas', 'locations', 'organizations', 'programs', 'offerings')


@FORMATS.checks("date", raises=ValueError)
def calendar_day(value):
    return not isinstance(value, str) or date.fromisoformat(value) is not None


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def distinct(pairs):
    require(len(pairs) == len(dict(pairs)), "Duplicate JSON key")
    return dict(pairs)


def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8'), object_pairs_hook=distinct)


def validate(data, name):
    schema = load(ROOT / 'schemas' / (name + '.schema.json'))
    validator = Draft202012Validator(schema, format_checker=FORMATS)
    problem = next(validator.iter_errors(data), None)
    if problem:
        # Don't echo unexpected keys, text, links or field values.
        path = '.'.join(map(str, problem.absolute_path)) or 'root'
        raise ValueError(f'{name} contract failed at {path} ({problem.validator})')


def rows(data):
    return {row['id']: row for key in COLLECTIONS for row in data[key]}


def check(data, previous=None):
    validate(data, 'directory')
    active = rows(data)
    retired = {row['id']: row['removedOn'] for row in data['retired']}
    require(len(active) == sum(len(data[k]) for k in COLLECTIONS), 'Duplicate active ID')
    require(len(retired) == len(data['retired']), 'Duplicate retirement')
    require(not retired.keys() & active.keys(), 'Retired ID in use')
    require(all(d <= data['asOf'] for d in retired.values()), 'Future retirement date')
    for row in active.values():
        require(row['updatedOn'] <= data['asOf'], 'Future update')
        for field in ('organizationId', 'programId'):
            if field in row:
                require(row[field] in active, 'Missing ' + field)
        for field in ('parents', 'serviceAreaIds', 'areaIds', 'locationIds'):
            require(set(row.get(field, [])) <= active.keys(), 'Missing reference in ' + field)
    # Resolve multiple parents and detect cycles even in unused areas.
    pending = {a['id']: set(a['parents']) for a in data['areas']}
    ancestors = {}
    while pending:
        ready = [k for k, parents in pending.items() if parents <= ancestors.keys()]
        require(ready, 'Area cycle')
        for key in ready:
            ancestors[key] = {key}.union(*(ancestors[p] for p in pending.pop(key)))
    for prog in data['programs']:
        for content in prog['translations'].values():
            require(content['reviewedOn'] <= prog['updatedOn'], 'Translation reviewed after revision')
    for o in data['offerings']:
        require(o['startsOn'] <= o['endsOn'], 'Dates reversed')
        require(o['verifiedOn'] <= o['updatedOn'] and o['verifiedOn'] < o['reviewDueOn'],
                'Invalid verification dates')
        require((o['delivery'] == 'online') == (not o['locationIds']), 'Check meeting locations')
        require(o['delivery'] == 'online' or o['serviceAreaIds'], 'Missing service area')
        e = o['eligibility']
        for kind in ('Grade', 'Age'):
            lo, hi = e['min'+kind], e['max'+kind]
            require(lo is None or hi is None or lo <= hi, 'Reversed ' + kind + ' limits')
    if previous is not None:
        check(previous)
        require(previous['asOf'] <= data['asOf'], 'Older snapshot')
        for tomb in previous['retired']:
            require(retired.get(tomb['id']) == tomb['removedOn'], 'Retirement changed or lost')
        for key, old in rows(previous).items():
            if key not in active:
                require(key in retired and retired[key] >= previous['asOf'], 'Unrecorded removal')
            elif old != active[key]:
                new = active[key]
                require(old['revision'] < new['revision'] and old['updatedOn'] <= new['updatedOn'],
                        'Changed record without newer revision')
                for parent in ('organizationId', 'programId'):
                    require(old.get(parent) == new.get(parent), 'Reassigned stable ID')
    return ancestors


def normalize(s):
    return ' '.join(''.join(c for c in unicodedata.normalize('NFKD', s.casefold())
                            if not unicodedata.combining(c)).split())


def matches(snapshot, filters):
    """Reference search for conformance fixtures. No logging or storage."""
    ancestors = check(snapshot)
    index = rows(snapshot)
    result = []
    for o in sorted(snapshot['offerings'], key=lambda row: row['id']):
        if o['endsOn'] < snapshot['asOf']:
            continue
        if any(k in filters and filters[k] != o[k] for k in ('cost', 'delivery')):
            continue
        if 'language' in filters and filters['language'] not in o['languages']:
            continue
        if 'area' in filters and not any(filters['area'] in ancestors[a] for a in o['serviceAreaIds']):
            continue
        e = o['eligibility']
        if any(k in filters and e[limit+k.title()] is not None and
               compare(filters[k], e[limit+k.title()])
               for k in ('age', 'grade')
               for limit, compare in [('min', int.__lt__), ('max', int.__gt__)]):
            continue
        prog = index[o['programId']]
        words = [index[prog['organizationId']]['name']]
        for t in prog['translations'].values():
            words.extend([t['title'], t['summary'], *t['keywords']])
        if not all(token in normalize(' '.join(words)) for token in normalize(filters.get('q','')).split()):
            continue
        lang = filters.get('lang', 'en')
        result.append(dict(offeringId=o['id'], contentLanguage=lang if lang in prog['translations'] else 'en'))
    return {'results': result}


def compare(cases, actual):
    require(isinstance(actual, dict) and set(actual) == {c['id'] for c in cases},
            'Expected one response per case ID')
    for case in cases:
        response = actual[case['id']]
        validate(response, 'results')
        require(response == case['expected'], 'Unexpected results for ' + case['id'])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('kind', choices=['snapshot', 'review', 'responses'])
    p.add_argument('file', type=Path)
    p.add_argument('--previous', type=Path)
    args = p.parse_args()
    try:
        data = load(args.file)
        if args.kind == 'snapshot':
            check(data, load(args.previous) if args.previous else None)
        elif args.kind == 'review':
            validate(data, 'review')
        else:
            compare(load(ROOT/'examples/search-cases.json'), data)
    except (ValueError, OSError) as exc:
        p.exit(1, f'FAIL: {exc}\n')
    print(f'PASS: {args.kind}')


if __name__ == '__main__':
    main()
