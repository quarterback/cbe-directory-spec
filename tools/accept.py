"""Run the read-only tests against a dedicated test deployment seeded with examples/directory.json."""
import argparse
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, build_opener
import json
from tools.check import ROOT, check, distinct, load, require, validate


class NoRedirects(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def exercise(get):
    seed = load(ROOT/'examples/directory.json')
    snapshot = get('/export')
    check(snapshot)
    for key in seed:
        if isinstance(seed[key], list):
            require(sorted(seed[key],key=lambda r:r['id']) == sorted(snapshot[key],key=lambda r:r['id']),
                    'Load the supplied snapshot in an isolated test environment')
        else:
            require(seed[key] == snapshot[key], 'Set the test clock to the snapshot date')
    for row in seed['offerings']:
        require(get('/offerings/'+row['id']) == row, 'Detail mismatch '+row['id'])
    get('/offerings/L-099', 404)
    for invalid in ('age=-1', 'age=121', 'grade=13', 'unknown=1', 'age=8&age=9'):
        get('/offerings?'+invalid, 400)
    cases = load(ROOT/'examples/search-cases.json')
    failures = []
    for case in cases:
        query = urlencode(case['query'])
        response = get('/offerings'+('?' + query if query else ''))
        validate(response, 'results')
        if response != case['expected']:
            failures.append(case['id'])
    require(not failures, 'Failed cases: ' + ', '.join(failures))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('origin', help='Test origin only, e.g. http://localhost:8000')
    origin = parser.parse_args().origin.rstrip('/')
    u = urlsplit(origin)
    if not u.hostname or u.username or u.password or u.path or u.query or u.fragment or not (
        u.scheme == 'https' or u.scheme == 'http' and u.hostname in ('localhost', '127.0.0.1', '::1')):
        parser.error('Use an HTTPS origin or local HTTP, without credentials, path, query or fragment.')
    opener = build_opener(NoRedirects())

    def get(path, expected=200):
        try:
            reply = opener.open(origin+'/v1/directory'+path, timeout=10)
        except HTTPError as err:
            reply = err
        with reply:
            require(reply.status == expected, f'Expected HTTP {expected}, received {reply.status}')
            if expected != 200:
                return
            require(reply.headers.get_content_type() == 'application/json','Expected JSON')
            return json.loads(reply.read(2_000_000),object_pairs_hook=distinct)

    try:
        exercise(get)
    except (OSError, URLError, ValueError) as err:
        parser.exit(1, f'FAIL: {err}\n')
    print('PASS: snapshot, details, retirement, invalid filters and search fixtures')


if __name__ == '__main__':
    main()
