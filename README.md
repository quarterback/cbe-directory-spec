# CBE public directory specification

**Phase 1 · Proposed contract v1.0 · For QualityWorks and the Center for Black Excellence**

A family should be able to find a program, compare dates, cost and location, and reach the right signup page without creating a child profile. Staff should be able to update one program without retyping the organization or changing past sessions.

Start with [the next demo](docs/next-demo.md). It describes what CBE should see and what QualityWorks should bring. The [data rules](docs/directory.md) and [OpenAPI contract](openapi/directory.json) describe the proposed interface. QualityWorks can keep its existing application and choose how to store the public records.

**No child data in the Hub.** Keep child profiles, household links, uploads, portfolio sharing and application answers out of this release. The [data boundary](docs/boundary.md) covers the screens, servers, migration, logs and third parties.

## Run the checks

Use Python 3.11 or later. Run from the repository root.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m tools.check snapshot examples/directory.json
python -m tools.check review examples/review.json
```

The tests use fictional public programs and no person records. They exercise the reference rules. Passing them alone says nothing about the deployed Hub.

## Check an implementation

1. In an isolated test environment, load [the sample records](examples/directory.json). Set the test clock to Jan. 10, 2027, the snapshot date. Keep the public site and its analytics separate.
2. Implement or map the three read-only routes. Use [the expected search results](examples/search-cases.json) as fixtures. Exercise the real query code. Do not hard-code replies.
3. From this repository, run the following command with the test origin. The runner uses only GET, sends no credentials and refuses redirects.

```sh
python -m tools.accept http://localhost:8000
```

The runner compares the entire snapshot, four details, one retired listing, five invalid requests and 16 search cases. It stops on a contract error. For a site behind sign-in, run it on an internal test instance without opening the site to the public.

For offline review, put each search response under its case ID in one JSON object. Each value has the same shape as the case's `expected` field. Save exports and results under the ignored `local/` folder.

```sh
python -m tools.check responses local/responses.json
python -m tools.check snapshot local/new.json --previous local/old.json
```

The offline checks cover response shape, results, references, revisions and removals. They cannot establish what a backend stores or whether a description contains personal information. Complete the manual checks in [the review guide](docs/next-demo.md).

## Related work

- [CBE design specification](https://github.com/quarterback/cbe-design-spec) covers the interface, typography, writing and accessibility.
- [Common App contract](https://github.com/quarterback/common-app/blob/main/docs/contract.md) separates public listings, private applications and CRM tasks. Only the narrow review example is carried over here.
- [kidpermissions](https://github.com/quarterback/kidpermissions) belongs to separate, future services. The public directory has no reason to query it.

This repository defines a proposed interface and acceptance tests. It contains no deployment credentials, production connector or vendor code.
