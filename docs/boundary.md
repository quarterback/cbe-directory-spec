# What stays out of the Hub

The directory describes opportunities. A minimum age belongs to a program. A particular child's age, interests and enrollment belong outside the directory.

| Allowed for the public directory | Excluded from Phase 1 |
| --- | --- |
| Public organization name, website and contact page | People, household relationships, school records, caregiver authority |
| Published program descriptions, eligibility ranges and service areas | A child's name, school, date of birth, address, location or persistent identifier |
| Public session dates, prices, delivery languages and availability | Applications, decisions, attendance, referrals, individual recommendations |
| Public signup destination with a listing ID | Identity tokens, tracking parameters, linked profiles or application references |
| Listing revision and review dates | Private notes, files, portfolios, share links, consent logs or raw CRM records |

## Required controls

1. Disable child collection at the server as well as in the interface. Remove onboarding prompts, uploads, portfolio routes, sharing and child-specific matching. Do not import household records. Disable any existing share links. If records already exist, restrict access, report the inventory privately to CBE and agree on handling before deletion.
2. Keep staff and organization authentication outside public exports. Give public readers no write privileges. Confirm that only assigned editors can change listings. Review organization claims separately.
3. Allow only declared fields. Reject an entire invalid record before writing, queueing or forwarding it. Keep rejected values out of diagnostics. Separate private editorial drafts from published text. Require a person to check descriptions, contacts, translations and link destinations for personal details before publishing.
4. Use search filters transiently. Do not persist individual queries, link them to accounts or forward them to analytics or translation services. Suppress raw query strings and request bodies in browser telemetry, edge, application and error logs. Use a no-referrer policy on outbound registration links. Keep public filters separate from any private account history.
5. Remove open-ended family intake and attachment fields from Phase 1. Where public feedback is needed, offer structured issue types and public listing IDs. Keep unsolicited personal information out of directory records and define who handles accidental disclosures.
6. Do not connect the Hub to child records, school systems, kidpermissions, Common App submissions or donor CRM credentials. No child lookup, including a yes/no lookup, is needed here. Update public privacy and onboarding copy to match what ships.

## Demonstrate the boundary

In a test copy, use a fictional extra field such as `childId: "TEST-ONLY"` at import and edit time. Show rejection and the unchanged database. Check that the marker is absent from exports, queues, telemetry and logs. Show that disabled features cannot accept a write and that previously issued test links no longer work. Confirm a public signup click sends only the intended public destination. Record results without including private values.

Schema tests check field names, formats and relationships. They cannot inspect vendor storage or identify personal information hidden in permitted prose or URL paths. CBE needs evidence from the implementation before release.
