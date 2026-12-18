import copy
import unittest
from urllib.parse import parse_qsl
from jsonschema import Draft202012Validator
from tools.check import ROOT, check, load, matches, validate, compare
from tools.accept import exercise

class DirectoryTests(unittest.TestCase):
    def setUp(self):
        self.data = load(ROOT/'examples/directory.json')
        self.offer = self.data['offerings'][0]
        self.cases = load(ROOT/'examples/search-cases.json')

    def test_schemas(self):
        for path in (ROOT/'schemas').glob('*.json'):
            Draft202012Validator.check_schema(load(path))
        check(self.data)

    def test_public_api(self):
        spec = load(ROOT/'openapi/directory.json')
        self.assertEqual(len(spec['paths']),3)
        for ops in spec['paths'].values():
            self.assertEqual(list(ops),['get'])
            ref = ops['get']['responses']['200']['content']['application/json']['schema']['$ref']
            path,_,pointer=ref.partition('#')
            schema=load(ROOT/'openapi'/path)
            for part in pointer.split('/')[1:]:
                schema=schema[part]
            self.assertEqual(schema['type'],'object')

    def test_search_contract(self):
        for case in self.cases:
            with self.subTest(case=case['id']):
                self.assertEqual(matches(self.data,case['query']),case['expected'])

    def test_full_acceptance_runner(self):
        def mock(path, expected=200):
            if path=='/export': return self.data
            if path.startswith('/offerings/'):
                row=next((o for o in self.data['offerings'] if path.endswith('/'+o['id'])),None)
                self.assertEqual(200 if row else 404,expected)
                return row
            params=parse_qsl(path.partition('?')[2])
            query=dict(params)
            for k in ('age','grade'):
                if k in query:query[k]=int(query[k])
            if len(params)!=len(query) or 'unknown' in query or not 0<=query.get('age',0)<=120 or not 0<=query.get('grade',0)<=12:
                self.assertEqual(expected,400)
                return
            self.assertEqual(expected,200)
            return matches(self.data,query)
        exercise(mock)

    def test_extra_keys_at_every_level(self):
        for target in [self.data,self.offer,self.offer['eligibility'],self.data['programs'][0]['translations']['en'],
                       self.data['organizations'][0],self.data['locations'][0],self.data['retired'][0]]:
            for field in ('childId','grade','household','portfolio','notes','applicant','trackingId'):
                target[field]='synthetic'
                with self.assertRaises(ValueError):check(self.data)
                del target[field]

    def test_failed_results(self):
        answers={c['id']:c['expected'] for c in self.cases}
        compare(self.cases,answers)
        bad=copy.deepcopy(answers)
        bad['spanish-title']['results']=[]
        with self.assertRaises(ValueError):compare(self.cases,bad)
        bad['catalog']['results'][0]['profile']='synthetic'
        with self.assertRaises(ValueError):validate(bad['catalog'],'results')

    def test_pilot_review(self):
        pilot=load(ROOT/'examples/review.json')
        validate(pilot,'review')
        for mutation in [dict(partner='ORG-022'),dict(cycle='2028'),dict(student='test'),dict(notes='test')]:
            with self.assertRaises(ValueError):validate({**pilot,**mutation},'review')

    def test_bad_offerings(self):
        for mutation in [dict(programId='PROG-999'),dict(delivery='online'),dict(locationIds=[]),
                         dict(endsOn='2026-01-01'),dict(endsOn='2027-02-30'),dict(verifiedOn='2030-01-01'),
                         dict(signupUrl='https://example.org/?child=test'),dict(signupUrl='http://example.org'),
                         dict(eligibility={**self.offer['eligibility'],'maxAge':4})]:
            with self.subTest(fields=list(mutation)):
                changed=copy.deepcopy(self.data)
                changed['offerings'][0].update(mutation)
                with self.assertRaises(ValueError):check(changed)

    def test_duplicates(self):
        self.data['offerings'].append({**self.offer,'revision':2})
        with self.assertRaises(ValueError):check(self.data)

    def test_circular_areas(self):
        self.data['areas'][0]['parents']=['AREA-PDX']
        with self.assertRaises(ValueError):check(self.data)

    def test_revision(self):
        previous=copy.deepcopy(self.data)
        self.offer['availability']='closed'
        with self.assertRaises(ValueError):check(self.data,previous)
        self.offer['revision']+=1
        check(self.data,previous)
        self.offer['programId']='PROG-3'
        with self.assertRaises(ValueError):check(self.data,previous)

    def test_retirement(self):
        previous=copy.deepcopy(self.data)
        self.data['offerings'].pop(0)
        with self.assertRaises(ValueError):check(self.data,previous)
        self.data['retired'].append(dict(id='L-101',removedOn=self.data['asOf']))
        check(self.data,previous)
        self.data['retired'].pop(0)
        with self.assertRaises(ValueError):check(self.data,previous)

    def test_expired(self):
        self.data['asOf']='2028-01-01'
        self.assertEqual(matches(self.data,{}),{'results':[]})

    def test_multiple_parents(self):
        self.data['areas'][1]['parents'].append('AREA-WASH')
        self.assertEqual(len(matches(self.data,dict(area='AREA-WASH'))['results']),3)

if __name__=='__main__':
    unittest.main()
