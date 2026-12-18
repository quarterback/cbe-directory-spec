# Instructions for the implementing team

1. Read README.md, docs/boundary.md and docs/next-demo.md before changing the Hub. Apply the separate CBE design specification to user-facing screens.
2. Document the existing data model and map fields to schemas/directory.schema.json. Adapt the vendor implementation. Preserve stable public IDs and existing public links. Flag unmapped records for review.
3. Keep all participant and household data outside the Hub. Disable child features on the server. Use only the fictional public fixtures for tests. Do not add secrets, live database exports or personal details to this repository.
4. Implement openapi/directory.json with strict response fields and validated parameters. Keep private services and the internal review event out of public routes.
5. Run the reference tests and run tools.accept against an isolated, seeded implementation. Fix discrepancies in the implementation. Document any proposed contract change separately for CBE review. Never weaken cases to obtain a pass.
6. Return the evidence listed in docs/next-demo.md, including manual checks that automated tests cannot cover. Report the build and environment tested. Do not claim deploy readiness from fixture tests alone.
