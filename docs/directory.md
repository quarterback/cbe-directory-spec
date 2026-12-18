# Directory contract v1.0

## Relationships

One organization runs many programs. A program describes an ongoing activity. An offering is a dated run of that activity and owns its signup destination, eligibility, meeting details, price and availability. The offering ID is the listing ID used at the integration boundary. Keep it stable when a schedule changes. A new cohort receives a new ID.

The [snapshot schema](../schemas/directory.schema.json) defines the allowed fields. It describes exchanges, leaving internal storage choices to the implementation team.

- An offering can meet at multiple public locations. Split it into separate offerings if sites have different enrollment, schedules or seat availability.
- A location describes a meeting place. Service areas describe whom an offering serves. A Portland classroom can serve a wider area. Never infer service coverage from an address alone.
- City, county and region records have durable IDs and can have multiple parents. Use reviewed relationships. The fixture illustrates a limited service geography, not a complete map of Portland. A county search includes explicit matches and their descendants. A city filter only matches that city or its descendants. List all intended cities explicitly when needed.
- Online is a delivery mode. An empty service-area list is allowed only for online delivery and means no specific geographic match. Such listings appear without geography filters. Use explicit areas for geographically restricted online programs.
- Store reviewed content by locale. The six initial keys are en, es, ar, am, fr and so. English is required for this pilot. Missing translations fall back to English with a visible label. Activity languages are separate. Review dates describe actual review. If source text changes, flag affected translations for review and withhold stale text until checked.
- Age limits are inclusive in years. Grade 0 means kindergarten. A null lower or upper bound means no restriction on that side. Hold unverified requirements for staff review. Do not invent an age from a grade.
- Dates are calendar dates in Pacific time. Schedule text supplies the public meeting time. Review dates, availability and end dates have different meanings. Flag overdue reviews for staff. Do not claim fresh verification until someone checks the listing.

## Public API

See [OpenAPI 3.1](../openapi/directory.json). Keep the schemas beside the OpenAPI file when importing it into tools. These are proposed paths. The sample suite assumes an isolated tenant and the snapshot clock.

| GET route | Returns |
| --- | --- |
| `/v1/directory/export` | One consistent JSON snapshot of published records and removed IDs, with version and date. No account required for public discovery. |
| `/v1/directory/offerings` | All matching IDs and actual display locale, sorted by ID. Join to the public snapshot or detail route. |
| `/v1/directory/offerings/{id}` | One published offering. Unknown or retired IDs return 404. |

All successful responses use application/json. Return 400 for malformed, duplicate or unknown query parameters. Use 200 with empty results for a valid search without matches. Never echo submitted values on errors.

Search combines filters with AND. Match every whitespace-separated word as a case-insensitive, accent-insensitive substring across the organization name and all reviewed titles, summaries and keywords. Use keywords for synonyms. A search in Spanish can match English words and still display the Spanish title. The reference code uses Unicode NFKD normalization and case folding. Only the offering's delivery languages affect the language filter. Hide ended offerings from search, retain published details until retirement and label full, closed or waitlisted offerings accurately.

## Export and migration

Use positive integer revisions, increasing on every change, and nondecreasing update dates. Never reassign an ID to a different owner or reuse a retired ID. Retain explicit removal rows with IDs and dates across snapshots. Validate a complete snapshot before replacing the previous one. If validation fails, keep the last known good copy and report the error without the source values. Preserve mappings from old source IDs to CBE IDs separately. Review ambiguous matches manually.

## Listing review pilot

[The existing schema](../schemas/review.schema.json) comes from [Common App](https://github.com/quarterback/common-app/blob/main/docs/review.schema.json). It admits only the two pilot organization/listing pairs and spring 2027. The review example uses that separate pilot ID set. The directory examples deliberately use unrelated IDs.

A future authenticated CBE connector maps a verified source record to a CBE listing and emits only kind, partner, listing and cycle. Check the mapping and active cycle before sending. Deduplicate by listing and cycle across both directories. Hold unmapped entries for staff. The proposed internal route is `POST /internal/v1/listing-reviews`. Do not expose it on the public Hub. Approve new mappings and version the pilot contract before expanding it. The included validator checks shape and the pilot pairs. It does not deliver events or implement authentication.
