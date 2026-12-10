1. Chosen track: backend search API.
2. Experience ranges used the last number, dropping eligible 0-2 and 1-3 posts; now use the minimum.
3. City aliases were case-sensitive; now normalize case and whitespace before alias lookup.
4. Duplicate keys were case-sensitive; now compare company/title and canonical city, ignoring URL tracking.
5. Filter fresher eligibility before deduplication so senior variants cannot hide eligible posts.
6. Added non-mutating search with city/title filters and newest-first ISO date sorting.
7. Added Flask GET /jobs, fresher_only validation, JSON HTTP errors and GET /health.
8. Added regression/API tests; original tests and all 325 source records remain unchanged.
9. Discarded no starter code beyond the replaced buggy logic; frontend was not the selected track.
10. Public hosting is not configured; the API runs locally and includes a production start command.
