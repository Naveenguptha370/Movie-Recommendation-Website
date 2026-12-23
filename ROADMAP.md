# CineMatch Development Roadmap

This is a planning document, not a record of completed GitHub activity. The 105 tasks are small, independently valuable development units. The 110 PR entries are proposals with reserved number placeholders; create an actual branch, commit, or PR only for real, reviewed work. The current implementation is delivered as working code on a feature branch; none of the proposal numbers below imply a merged or opened PR.

## 105 commit-sized development tasks

### Foundation and persistence
1. `chore: establish Flask application factory` — Make configuration and app construction reusable by the server and tests.
2. `chore: load local environment configuration` — Read `.env` without tracking credentials.
3. `chore: configure safe session defaults` — Set HTTP-only and same-site cookies and document HTTPS settings.
4. `feat: configure SQLite as the default store` — Place the local database in Flask's instance directory.
5. `feat: add SQLAlchemy migration support` — Track schema changes with Alembic.
6. `feat: initialize the database on first run` — Create the initial schema and seed an empty catalog.
7. `chore: declare application dependencies` — Keep runtime and test dependencies installable from one manifest.
8. `chore: ignore local secrets and databases` — Keep `.env`, SQLite files, caches, and virtual environments out of Git.
9. `docs: add environment variable example` — Explain the optional provider key and required deployment secrets.
10. `test: verify application factory isolation` — Confirm test settings and temporary SQLite databases are honored.

### Data model
11. `feat: add user account model` — Store unique username/email, password hash, role, and creation time.
12. `feat: add movie catalog model` — Store discoverable movie metadata and optional TMDB identity.
13. `feat: add watchlist relationship` — Link users and movies with a uniqueness constraint.
14. `feat: add user movie ratings` — Store one validated 1–5 rating per user and movie.
15. `feat: add user genre preferences` — Persist favorite genres and language preference.
16. `feat: add viewing history` — Record authenticated movie-detail views.
17. `feat: index movie discovery fields` — Index title, release date, popularity, and rating.
18. `feat: enforce foreign key cascades` — Remove dependent per-user and per-movie records safely.
19. `feat: add rating range constraint` — Reject values outside the supported rating scale in SQLite.
20. `feat: seed a varied starter collection` — Include useful sample films when no provider key exists.

### Authentication and account
21. `feat: register CineMatch accounts` — Validate input and enforce unique identities.
22. `feat: hash account passwords` — Use the framework's secure password hashing implementation.
23. `feat: sign in with username or email` — Create a session after constant-time hash verification.
24. `feat: sign out authenticated users` — Clear the current session through a protected endpoint.
25. `feat: protect private API responses` — Return a safe JSON 401 for signed-out API requests.
26. `feat: protect administrator views` — Restrict administrative screens and actions to admin roles.
27. `feat: manage profile preferences` — Update username, favorite genres, and language.
28. `feat: provision administrators interactively` — Add an explicit CLI command without default credentials.
29. `feat: protect form and API mutations with CSRF` — Use same-session CSRF tokens for write requests.
30. `test: cover account and permission boundaries` — Verify validation, hashing, login, logout, and role checks.

### Movie discovery and API
31. `feat: expose a paginated movie catalog` — Bound page size and return pagination metadata.
32. `feat: search movie titles and overviews` — Support case-insensitive catalog search.
33. `feat: filter movies by genre` — Match normalized movie genres.
34. `feat: filter movies by release year` — Support exact year and inclusive year ranges.
35. `feat: sort movies by popularity` — Make popularity the reliable default ordering.
36. `feat: sort movies by rating` — Rank highly rated films first with stable tie-breaking.
37. `feat: sort movies by title or recency` — Add predictable alphabetical and newest-first options.
38. `feat: expose trending movies` — Provide a dedicated trending feed.
39. `feat: expose top-rated movies` — Provide a dedicated top-rated feed.
40. `feat: return community rating aggregates` — Include average and count without exposing private ratings.

### TMDB, details, and browsing
41. `feat: add optional TMDB client` — Keep API credentials server-side and bound request timeouts.
42. `feat: map TMDB movie records` — Normalize identifiers, dates, genres, scores, and image paths.
43. `feat: synchronize trending TMDB titles` — Persist optional trending results to the local catalog.
44. `feat: enrich search with TMDB results` — Search the provider only when configured and local results are empty.
45. `feat: load TMDB credits and trailers` — Enrich a movie detail record when provider data is available.
46. `fix: surface movie provider outages safely` — Return a clear error rather than hiding failed integrations.
47. `feat: provide movie detail pages` — Show overview, release data, cast, director, and trailer when available.
48. `feat: show related movies` — Suggest local titles that share genres with the current movie.
49. `feat: record authenticated movie views` — Feed viewing behavior into the recommendation profile.
50. `test: cover catalog and provider fallback behavior` — Exercise local data paths without a TMDB key.

### Watchlist and ratings
51. `feat: add movies to a personal watchlist` — Enforce ownership and prevent duplicate saves.
52. `feat: list saved movies` — Return only the current user's saved titles.
53. `feat: remove an owned watchlist item` — Prevent cross-account deletion by guessing an entry ID.
54. `feat: rate a movie from one to five` — Validate integer ratings at the API boundary.
55. `feat: update an existing movie rating` — Keep a single user rating per title.
56. `feat: display community movie ratings` — Report aggregate average and number of votes.
57. `feat: display a user's current rating` — Return only the caller's rating alongside public aggregates.
58. `feat: prevent related-row orphans` — Cascade movie and account removals to watchlist and ratings.
59. `test: cover duplicate and cross-user watchlist actions` — Verify authorization and database uniqueness.
60. `test: cover rating creation updates and aggregates` — Verify invalid values and average calculations.

### Recommendation engine
61. `feat: score favorite genre matches` — Give explicit genre preferences a transparent ranking weight.
62. `feat: learn genre weights from ratings` — Reward liked genres and reduce affinity for low-rated genres.
63. `feat: include watchlist interest in ranking` — Use saved titles as a positive genre signal.
64. `feat: include viewing history in ranking` — Use explored titles as a lighter preference signal.
65. `feat: exclude saved titles from recommendations` — Avoid suggesting a title already on the watchlist.
66. `feat: exclude already-rated titles from recommendations` — Keep recommendation results focused on unseen choices.
67. `feat: rank new accounts by popular titles` — Provide a useful fallback before preference data exists.
68. `feat: bound recommendation result size` — Cap client-selected result limits.
69. `feat: expose personalized recommendation API` — Return the signed-in user's ordered picks.
70. `test: verify content-based ranking and fallback` — Test preferences, activity signals, exclusions, and tie-breaks.

### Interface and administration
71. `feat: build shared responsive navigation` — Keep public and signed-in destinations easy to reach.
72. `feat: create discovery and trending pages` — Connect catalog pages to their API feeds.
73. `feat: add debounced movie search` — Reduce needless catalog requests while typing.
74. `feat: add genre year and sort controls` — Keep filters coordinated with server-side pagination.
75. `feat: create reusable movie cards` — Present artwork, rating, genre, year, and save action consistently.
76. `feat: create a dynamic movie detail view` — Load movie content and interactions from the API.
77. `feat: create registration and login forms` — Submit to the real account endpoints with useful feedback.
78. `feat: create personal watchlist and recommendation views` — Render private lists and empty states.
79. `feat: create profile preference controls` — Persist editable favorite genres and language.
80. `feat: create an administrator dashboard` — Provide collection, member, and activity management.
81. `feat: add administrator movie creation` — Validate and persist a movie from the dashboard.
82. `feat: add administrator movie editing` — Update existing catalog fields through the protected API.
83. `feat: add administrator movie deletion` — Remove a title and its dependent data.
84. `feat: add administrator member controls` — Change roles or remove accounts with safeguards.
85. `feat: add catalog statistics` — Show useful counts for users, titles, saves, and ratings.

### Quality, accessibility, and delivery
86. `style: add premium dark visual system` — Define colors, surfaces, typography, and component states.
87. `style: make layouts mobile responsive` — Fit discovery, details, forms, and admin tools to small screens.
88. `feat: add loading empty and error states` — Keep asynchronous pages understandable in every state.
89. `feat: add accessible toast feedback` — Announce successful actions and actionable errors.
90. `feat: honor reduced motion preferences` — Disable nonessential transitions for users who request it.
91. `a11y: add semantic labels and focus states` — Make forms, navigation, ratings, and controls keyboard-friendly.
92. `security: avoid rendering user data as HTML` — Use safe text rendering for dynamic movie and member content.
93. `security: avoid exposing secrets and password data` — Keep secrets server-side and serialize safe account fields only.
94. `test: verify all required pages render` — Catch broken routes and template regressions.
95. `test: verify admin CRUD and role checks` — Cover both forbidden and permitted administrative flows.
96. `docs: document installation and first run` — Explain dependencies, environment, migrations, and local startup.
97. `docs: document public and protected APIs` — Describe inputs, access, CSRF, and response behavior.
98. `docs: document testing and administrator setup` — Make verification and secure admin creation repeatable.
99. `docs: record independent task roadmap` — Maintain the 105-task development sequence.
100. `docs: record proposed pull request roadmap` — Keep proposals distinct from actual GitHub history.
101. `chore: add Git ignore rules for local artifacts` — Prevent databases, keys, and test output from entering commits.
102. `test: verify startup applies a migration` — Check that an empty SQLite database reaches the current schema.
103. `perf: bound catalog and admin list responses` — Avoid unbounded responses and enforce pagination limits.
104. `security: keep TMDB requests server-side` — Ensure credentials and user account data are not sent to the provider.
105. `chore: verify clean checkout setup` — Confirm install, startup, and tests work from documented instructions.

## 110 proposed pull requests

Every `PR #___` is a placeholder only. Each proposal names the work, associated feature, expected test, and acceptance condition. Split, combine, reorder, or close proposals based on real implementation and review; do not open duplicate or empty pull requests to meet a target.

### Project setup and data foundation
1. **PR #___ — `chore: establish the Flask application factory`** — Description: Create reusable app construction for the server and tests. | Related feature: Project setup. | Testing: Construct app with isolated test settings. | Acceptance: `python app.py` and the test fixture both build the app.
2. **PR #___ — `chore: add environment-based configuration`** — Description: Load secrets and local settings from environment variables. | Related feature: Configuration. | Testing: Verify configured and unset values. | Acceptance: No secret is committed and an example env file documents variables.
3. **PR #___ — `feat: configure SQLite and SQLAlchemy`** — Description: Set SQLite as the default persistent store and initialize ORM integration. | Related feature: Database. | Testing: Start against a temporary SQLite URL. | Acceptance: First run creates a usable database.
4. **PR #___ — `feat: add schema migration workflow`** — Description: Track schema changes with Flask-Migrate and Alembic. | Related feature: Database migrations. | Testing: Upgrade an empty database and inspect current revision. | Acceptance: Migration history can be applied and extended.
5. **PR #___ — `feat: add relational user and movie models`** — Description: Create account and catalog tables with typed fields and timestamps. | Related feature: Database models. | Testing: Persist and reload sample user/movie rows. | Acceptance: The required columns and primary keys exist.
6. **PR #___ — `feat: model watchlists preferences and viewing history`** — Description: Add user-specific activity relations and cascade behavior. | Related feature: Database relationships. | Testing: Delete a parent and assert owned rows are removed. | Acceptance: No orphaned activity records remain.
7. **PR #___ — `feat: enforce unique user ratings and watchlist entries`** — Description: Add database constraints for duplicate activity. | Related feature: Data integrity. | Testing: Attempt duplicate inserts. | Acceptance: A user can save/rate a title at most once.
8. **PR #___ — `feat: seed a realistic local movie collection`** — Description: Populate an empty database with varied films and working metadata. | Related feature: Local fallback. | Testing: Initialize an empty SQLite database twice. | Acceptance: First initialization seeds useful films and later starts do not duplicate them.
9. **PR #___ — `chore: add local secrets and database ignore rules`** — Description: Exclude `.env`, SQLite files, caches, and virtual environments. | Related feature: Repository hygiene. | Testing: Check `.gitignore` matches expected paths. | Acceptance: Local state stays out of source control.
10. **PR #___ — `docs: add environment example and database setup`** — Description: Document local configuration and SQLite location. | Related feature: Setup documentation. | Testing: Follow the documented setup in a clean checkout. | Acceptance: A new developer can configure the app without guessing.
11. **PR #___ — `test: cover initial schema and seed data`** — Description: Verify first-run persistence behavior. | Related feature: Database tests. | Testing: Run isolated SQLite initialization tests. | Acceptance: Schema, constraints, and sample rows are verified.

### Interface components and discovery pages
12. **PR #___ — `style: introduce the CineMatch dark design system`** — Description: Define reusable colors, typography, spacing, and surface tokens. | Related feature: UI foundation. | Testing: Render pages at desktop and mobile widths. | Acceptance: Shared styles consistently use the dark theme and accent palette.
13. **PR #___ — `feat: add shared navigation and footer`** — Description: Provide responsive public navigation and signed-in shortcuts. | Related feature: Navigation. | Testing: Render links for signed-out and signed-in users. | Acceptance: All requested destinations are reachable on desktop and mobile.
14. **PR #___ — `feat: build the discovery landing page`** — Description: Add the hero, browse action, and trending preview. | Related feature: Home. | Testing: Load `/` and assert catalog data appears. | Acceptance: Primary actions lead to working discovery routes.
15. **PR #___ — `feat: add reusable movie cards`** — Description: Display poster fallback, title, year, rating, genres, and save control. | Related feature: UI components. | Testing: Render poster-present and poster-missing cases. | Acceptance: Card actions are accessible and open the correct detail.
16. **PR #___ — `feat: add a loading and skeleton state system`** — Description: Communicate pending movie-feed requests. | Related feature: Loading UX. | Testing: Simulate a delayed feed. | Acceptance: Loading feedback gives way to content or a useful error.
17. **PR #___ — `feat: add responsive movie discovery page`** — Description: Present catalog cards and filters at common screen widths. | Related feature: Discover page. | Testing: Render catalog at mobile and desktop widths. | Acceptance: No horizontal overflow and cards remain usable.
18. **PR #___ — `feat: add trending movie page`** — Description: Connect a dedicated trending page to the trending API. | Related feature: Trending. | Testing: Verify data and empty state. | Acceptance: Trending cards link to real detail pages.
19. **PR #___ — `feat: add top-rated and genre browsing pages`** — Description: Provide rating-ordered discovery and genre shortcuts. | Related feature: Top rated and genres. | Testing: Select each route and a genre chip. | Acceptance: Both routes use server-backed catalog results.
20. **PR #___ — `feat: add catalog pagination controls`** — Description: Navigate bounded result pages while preserving active filters. | Related feature: Pagination. | Testing: Verify first, middle, and last pages. | Acceptance: Page controls match API metadata and do not repeat entries.
21. **PR #___ — `feat: add search and genre/year filters`** — Description: Combine search, genre, release year, and sorting. | Related feature: Search and filtering. | Testing: Exercise combined and cleared filters. | Acceptance: Results reflect all selected query values.
22. **PR #___ — `feat: debounce catalog search input`** — Description: Avoid issuing a request for every keystroke. | Related feature: Search performance. | Testing: Count requests during rapid typing. | Acceptance: The latest query wins and stale results do not replace it.

### Authentication and user profiles
23. **PR #___ — `feat: add account registration API`** — Description: Validate username, email, and password before storing an account. | Related feature: Authentication. | Testing: Cover invalid input and duplicates. | Acceptance: Valid users receive a session and safe profile response.
24. **PR #___ — `feat: add secure password hashing`** — Description: Store only Werkzeug password hashes. | Related feature: Authentication security. | Testing: Verify hash differs from input and checks correctly. | Acceptance: Plaintext passwords are never persisted or serialized.
25. **PR #___ — `feat: add login with username or email`** — Description: Authenticate either supported identity using stored hashes. | Related feature: Authentication. | Testing: Cover both identifiers and incorrect password. | Acceptance: Invalid credentials return a generic safe response.
26. **PR #___ — `feat: add logout and session handling`** — Description: Clear authenticated session state. | Related feature: Authentication. | Testing: Verify private routes reject the signed-out client. | Acceptance: Logout invalidates subsequent private API access.
27. **PR #___ — `feat: build registration and login pages`** — Description: Add validated forms with useful error feedback. | Related feature: Authentication UI. | Testing: Submit valid and invalid credentials from the pages. | Acceptance: Forms call the real auth endpoints and navigate after success.
28. **PR #___ — `feat: protect private pages and APIs`** — Description: Require login for profile, watchlist, and recommendation resources. | Related feature: Authorization. | Testing: Request each route anonymously. | Acceptance: API callers receive JSON 401 and page callers receive login flow.
29. **PR #___ — `feat: add profile and genre preferences`** — Description: Allow users to update identity display and favorite genres. | Related feature: Profile. | Testing: Save valid preferences and reject malformed values. | Acceptance: Saved preferences are available to recommendations.
30. **PR #___ — `feat: add preferred language setting`** — Description: Persist a validated language code in user preferences. | Related feature: Profile preferences. | Testing: Cover valid and invalid language codes. | Acceptance: Profile reads and updates the stored language.
31. **PR #___ — `feat: add secure administrator provisioning command`** — Description: Create admin users interactively without default credentials. | Related feature: Admin setup. | Testing: Verify command validation and password hashing. | Acceptance: Password input is hidden and duplicate accounts are refused.
32. **PR #___ — `security: enable CSRF protection for form and API writes`** — Description: Validate a session-bound token for state-changing requests. | Related feature: CSRF defense. | Testing: Assert missing token fails and valid token succeeds. | Acceptance: App pages expose the token and JS submits it safely.
33. **PR #___ — `test: cover authentication validation and permissions`** — Description: Add focused regression tests for account behavior. | Related feature: Auth tests. | Testing: Run auth and route authorization tests. | Acceptance: Hashing, uniqueness, login, logout, and safe access are verified.

### Catalog, search, and provider integration
34. **PR #___ — `feat: add movie list API with pagination`** — Description: Return bounded pages and metadata from SQLite. | Related feature: Movie API. | Testing: Verify page size and total/page fields. | Acceptance: Invalid page values cannot cause unbounded results.
35. **PR #___ — `feat: add movie title and overview search`** — Description: Search local data case-insensitively. | Related feature: Search. | Testing: Search a title fragment and overview phrase. | Acceptance: Matching results are stable and nonmatches return an empty list.
36. **PR #___ — `feat: add genre filtering`** — Description: Filter catalog results by a normalized genre name. | Related feature: Genres. | Testing: Cover matching, casing, and nonmatching genre. | Acceptance: Only titles carrying the selected genre are returned.
37. **PR #___ — `feat: add release year filters`** — Description: Support exact year and inclusive year bounds. | Related feature: Catalog filters. | Testing: Cover exact and range boundaries. | Acceptance: Missing release dates are excluded from year constraints.
38. **PR #___ — `feat: add popularity and rating sorting`** — Description: Rank catalog by meaningful values with stable tie breaks. | Related feature: Sorting. | Testing: Verify descending order and deterministic ties. | Acceptance: Supported sort parameters yield predictable results.
39. **PR #___ — `feat: add trending and top-rated API routes`** — Description: Publish dedicated feeds for discovery pages. | Related feature: Movie API. | Testing: Verify local fallback ordering. | Acceptance: Both routes work without TMDB credentials.
40. **PR #___ — `feat: add TMDB server-side client`** — Description: Fetch provider data with a private key, request timeout, and safe errors. | Related feature: TMDB integration. | Testing: Mock success, invalid JSON, and provider outage. | Acceptance: No key is sent to the browser and failures are explicit.
41. **PR #___ — `feat: normalize TMDB movie records`** — Description: Map images, dates, genres, votes, and IDs to the local schema. | Related feature: TMDB data. | Testing: Normalize records with missing optional fields. | Acceptance: Invalid provider fields do not corrupt stored records.
42. **PR #___ — `feat: sync optional TMDB trending titles`** — Description: Refresh the local trending collection when credentials are configured. | Related feature: Trending integration. | Testing: Mock a provider response and no-key setup. | Acceptance: Local seed data stays usable without a key.
43. **PR #___ — `feat: enrich empty local search with TMDB`** — Description: Search external titles only when local results are absent. | Related feature: Search integration. | Testing: Cover local hit, provider hit, and provider error. | Acceptance: Existing local matches do not trigger unnecessary provider calls.
44. **PR #___ — `feat: add movie detail API and view history`** — Description: Expose movie details and record authenticated views. | Related feature: Movie details. | Testing: Cover missing titles and signed-in view record. | Acceptance: Public movie data is safe and view history is user-scoped.

### Movie detail, watchlist, and ratings
45. **PR #___ — `feat: build movie detail experience`** — Description: Present title, release, runtime, overview, genres, and artwork. | Related feature: Movie details UI. | Testing: Render available and missing optional data. | Acceptance: Detail page fetches its movie and presents a useful fallback.
46. **PR #___ — `feat: enrich details with cast director and trailer`** — Description: Use TMDB credits and video metadata when available. | Related feature: Movie metadata. | Testing: Mock credits and no-trailer result. | Acceptance: External links are safe and absent values remain graceful.
47. **PR #___ — `feat: add related movie suggestions`** — Description: Find local movies with genre overlap. | Related feature: Similar movies. | Testing: Verify overlap and exclude current title. | Acceptance: Similar cards navigate to their own detail pages.
48. **PR #___ — `feat: add watchlist creation API`** — Description: Save a catalog movie to the current user's list. | Related feature: Watchlist. | Testing: Cover valid, missing, and repeated movie IDs. | Acceptance: Each user can save a title only once.
49. **PR #___ — `feat: add private watchlist API and page`** — Description: List saved titles and render the user's queue. | Related feature: Watchlist. | Testing: Compare two users' results. | Acceptance: No user's entries leak into another account.
50. **PR #___ — `feat: add watchlist removal controls`** — Description: Remove an owned entry from detail and list views. | Related feature: Watchlist. | Testing: Cover owner and non-owner deletion. | Acceptance: Cross-user entry IDs cannot remove another user's save.
51. **PR #___ — `feat: add movie rating API`** — Description: Create or update a single 1–5 star rating per user/title. | Related feature: Rating system. | Testing: Cover create, update, boundaries, and duplicates. | Acceptance: Rating values outside the allowed scale are rejected.
52. **PR #___ — `feat: display movie rating controls`** — Description: Let signed-in users rate a film from its detail page. | Related feature: Rating UI. | Testing: Submit each valid rating and verify current selection. | Acceptance: The control reflects the saved value and reports auth errors.
53. **PR #___ — `feat: expose average user rating and vote count`** — Description: Aggregate ratings separately from provider scores. | Related feature: Community ratings. | Testing: Verify average after multiple users rate. | Acceptance: Public aggregate never reveals individual user identities.
54. **PR #___ — `test: cover watchlist ownership and duplicates`** — Description: Add data integrity and authorization regression coverage. | Related feature: Watchlist tests. | Testing: Run isolated account scenarios. | Acceptance: Duplicate and cross-account writes are blocked.
55. **PR #___ — `test: cover rating updates and aggregates`** — Description: Verify rating persistence and displayed statistics. | Related feature: Rating tests. | Testing: Run rating API tests. | Acceptance: Updates replace prior values without duplicating rows.

### Recommendations and administration
56. **PR #___ — `feat: score recommendations from favorite genres`** — Description: Rank genre matches higher for a user's explicit preferences. | Related feature: Recommendation engine. | Testing: Compare matching and nonmatching candidates. | Acceptance: Favorite genres measurably influence ordering.
57. **PR #___ — `feat: include ratings in recommendation profiles`** — Description: Increase affinity for well-rated genres and reduce affinity for disliked genres. | Related feature: Recommendation engine. | Testing: Use contrasting rating histories. | Acceptance: Rating history changes the resulting order.
58. **PR #___ — `feat: use saves and views as recommendation signals`** — Description: Add lighter interest weights from watchlist and viewing history. | Related feature: Recommendation engine. | Testing: Verify saves/views affect relevant candidates. | Acceptance: Activity contributes without outweighing explicit ratings.
59. **PR #___ — `feat: exclude already saved or rated recommendations`** — Description: Keep recommendations focused on new titles. | Related feature: Recommendation results. | Testing: Mark candidates saved and rated. | Acceptance: Excluded candidates do not appear in output.
60. **PR #___ — `feat: add popularity fallback for new accounts`** — Description: Return useful popular titles before preference signals exist. | Related feature: Cold-start recommendations. | Testing: Query a new account with no activity. | Acceptance: Results are populated and ordered by popularity and rating.
61. **PR #___ — `feat: add authenticated recommendations API`** — Description: Return a bounded personalized list. | Related feature: Recommendation API. | Testing: Verify signed-out access and configurable limit. | Acceptance: Limit is capped and response contains safe movie fields.
62. **PR #___ — `feat: build recommendations page`** — Description: Render personalized cards and explain the recommendation signals. | Related feature: Recommendations UI. | Testing: Exercise populated and empty profiles. | Acceptance: Page links to details and shows a helpful cold-start state.
63. **PR #___ — `test: verify recommendation ranking and exclusions`** — Description: Cover genre affinity, feedback, and fallback. | Related feature: Recommendation tests. | Testing: Run deterministic service tests. | Acceptance: Tests would fail if ranking signals or exclusions were removed.
64. **PR #___ — `feat: add admin role and route protection`** — Description: Gate dashboard and admin API operations by role. | Related feature: Admin security. | Testing: Compare anonymous, member, and admin access. | Acceptance: Non-admin users cannot mutate administration data.
65. **PR #___ — `feat: add admin movie management API`** — Description: Create, edit, and delete movie catalog records. | Related feature: Admin dashboard. | Testing: Cover valid CRUD and invalid fields. | Acceptance: Only administrators can make catalog changes.
66. **PR #___ — `feat: add admin user management API`** — Description: List members, change roles, and safely remove accounts. | Related feature: Admin dashboard. | Testing: Verify self-protection and authorization. | Acceptance: Admin actions do not allow accidental self-lockout.

### API quality, security, and testing
67. **PR #___ — `feat: add admin dashboard statistics`** — Description: Count accounts, movies, saved items, and ratings. | Related feature: Admin dashboard. | Testing: Compare stats to fixture rows. | Acceptance: Counts update after successful operations.
68. **PR #___ — `feat: build admin dashboard forms`** — Description: Wire movie create/edit/delete and member controls to APIs. | Related feature: Admin UI. | Testing: Exercise each action using a test admin. | Acceptance: Changes persist and unauthorized users cannot load the page.
69. **PR #___ — `security: enforce CSRF on state-changing requests`** — Description: Protect browser-backed API mutations against cross-site requests. | Related feature: Web security. | Testing: Assert invalid token is rejected. | Acceptance: Legitimate same-origin forms and scripts work with a token.
70. **PR #___ — `security: harden session cookie defaults`** — Description: Document and configure HTTP-only, same-site, and HTTPS-only production cookies. | Related feature: Session security. | Testing: Inspect configured cookie flags. | Acceptance: Production configuration does not accept insecure cookie settings silently.
71. **PR #___ — `security: validate account and catalog inputs`** — Description: Reject malformed types, dates, ratings, genres, and identities. | Related feature: Input validation. | Testing: Exercise malformed JSON and boundary values. | Acceptance: Invalid user data returns safe validation errors.
72. **PR #___ — `security: keep provider credentials server-side`** — Description: Prevent TMDB credentials and internal hashes from entering browser JSON. | Related feature: Secret handling. | Testing: Inspect page source and API payloads. | Acceptance: Only public movie and user fields are serialized.
73. **PR #___ — `security: render dynamic content as text`** — Description: Prevent movie titles and user fields from becoming executable markup. | Related feature: XSS prevention. | Testing: Render HTML-like title/name values. | Acceptance: User-controlled strings remain inert text.
74. **PR #___ — `fix: return consistent safe API errors`** — Description: Format validation, auth, not-found, and provider failures as JSON. | Related feature: Error handling. | Testing: Exercise representative failing routes. | Acceptance: API errors do not expose tracebacks or internal secrets.
75. **PR #___ — `test: add isolated pytest app fixtures`** — Description: Run tests against independent in-memory SQLite databases. | Related feature: Test infrastructure. | Testing: Run suite repeatedly. | Acceptance: Tests are deterministic and do not alter a developer's local database.
76. **PR #___ — `test: cover all required page routes`** — Description: Smoke-test public, private, admin, and missing pages. | Related feature: UI tests. | Testing: Assert status and expected template landmarks. | Acceptance: Required routes render or enforce their intended access policy.
77. **PR #___ — `test: verify admin CRUD authorization`** — Description: Cover protected create, update, delete, and member management. | Related feature: Admin tests. | Testing: Run member and admin API clients. | Acceptance: All admin mutation paths reject non-admins.
78. **PR #___ — `test: verify movie filtering and pagination`** — Description: Assert API behavior for combined search and filter criteria. | Related feature: Catalog tests. | Testing: Run year, genre, sort, and page cases. | Acceptance: Returned metadata and records match query constraints.
79. **PR #___ — `test: verify SQLite cascades and uniqueness`** — Description: Check constraints and cleanup on real SQLite. | Related feature: Persistence tests. | Testing: Insert duplicates and delete parent rows. | Acceptance: Database-level invariants hold independently of UI checks.
80. **PR #___ — `chore: add repeatable local test command`** — Description: Document and standardize pytest invocation. | Related feature: Developer workflow. | Testing: Run the command from a clean setup. | Acceptance: A fresh checkout can execute the complete suite.

### Accessibility, performance, documentation, and deployment
81. **PR #___ — `a11y: add keyboard-accessible navigation`** — Description: Support clear focus and mobile menu state. | Related feature: Accessibility. | Testing: Navigate with keyboard and inspect expanded state. | Acceptance: Menu links and toggle have accessible names and state.
82. **PR #___ — `a11y: label forms and movie rating controls`** — Description: Associate inputs with labels and announce star choices. | Related feature: Accessibility. | Testing: Inspect accessible names and keyboard use. | Acceptance: Forms and ratings can be completed without a pointer.
83. **PR #___ — `a11y: honor reduced motion settings`** — Description: Reduce nonessential animation for operating-system preference. | Related feature: Accessibility. | Testing: Emulate reduced motion. | Acceptance: Motion-heavy effects are disabled or minimized.
84. **PR #___ — `feat: add accessible loading and empty states`** — Description: Announce asynchronous updates and provide next actions when lists are empty. | Related feature: UX accessibility. | Testing: Verify status and alert semantics. | Acceptance: Users can understand and recover from empty/error states.
85. **PR #___ — `perf: bound catalog and admin queries`** — Description: Apply server-side limits and indexes to common list operations. | Related feature: Performance. | Testing: Verify max page size and query ordering. | Acceptance: API cannot return unbounded catalog or member data.
86. **PR #___ — `perf: reduce catalog rating query overhead`** — Description: Fetch aggregates in batches rather than per movie card. | Related feature: Performance. | Testing: Count SQL statements for a page. | Acceptance: Rating data does not add one query per movie.
87. **PR #___ — `perf: lazy-load movie posters`** — Description: Defer off-screen poster downloads and handle broken artwork. | Related feature: Frontend performance. | Testing: Inspect loading behavior and broken-image fallback. | Acceptance: Cards remain legible if images fail.
88. **PR #___ — `docs: write setup and configuration guide`** — Description: Explain install, `.env`, SQLite, migrations, and app startup. | Related feature: Documentation. | Testing: Follow steps in a clean Python environment. | Acceptance: `python app.py` works without TMDB credentials.
89. **PR #___ — `docs: document authentication and movie APIs`** — Description: Describe endpoints, parameters, authorization, and CSRF requirements. | Related feature: API documentation. | Testing: Compare documentation with route behavior. | Acceptance: Each implemented route and access rule is documented.
90. **PR #___ — `docs: document administrator provisioning and safety`** — Description: Explain hidden-password CLI setup and production secrets. | Related feature: Security documentation. | Testing: Follow provisioning instructions. | Acceptance: No default administrator or key is implied.
91. **PR #___ — `docs: add screenshot capture section`** — Description: Reserve clear README locations for genuine UI captures. | Related feature: Project presentation. | Testing: Render README links and headings. | Acceptance: No fabricated screenshots are presented as real.
92. **PR #___ — `docs: add the 105-task development roadmap`** — Description: List small development tasks with meaningful scope. | Related feature: GitHub planning. | Testing: Count task entries and review uniqueness. | Acceptance: Exactly 105 task proposals are clearly labeled as planning.
93. **PR #___ — `docs: add 110 proposed pull request records`** — Description: Include titles, placeholders, descriptions, feature areas, tests, and acceptance criteria. | Related feature: GitHub planning. | Testing: Count proposals and check required fields. | Acceptance: The document does not imply proposals are actual PRs.
94. **PR #___ — `chore: add a reviewed feature branch workflow`** — Description: Describe focused branch, conventional commit, test, and review practices. | Related feature: GitHub workflow. | Testing: Review instructions against repository checks. | Acceptance: Only meaningful completed changes are proposed for merge.
95. **PR #___ — `ci: run pytest for pull requests`** — Description: Add a lightweight automated test workflow for supported Python versions. | Related feature: CI. | Testing: Trigger the workflow on a branch. | Acceptance: A failing test blocks a green check.
96. **PR #___ — `ci: lint and compile Python modules`** — Description: Add repeatable syntax/style checks suited to the project. | Related feature: CI quality. | Testing: Run checks locally and in CI. | Acceptance: Basic static issues are surfaced before review.
97. **PR #___ — `deploy: add production configuration guidance`** — Description: Document WSGI server, secrets, HTTPS cookies, and persistent SQLite volume. | Related feature: Deployment. | Testing: Validate documented environment names. | Acceptance: Production notes avoid Flask debug server and ephemeral storage.
98. **PR #___ — `deploy: add container build definition`** — Description: Package the app with a production WSGI server and writable data volume. | Related feature: Deployment. | Testing: Build and start a container with SQLite persistence. | Acceptance: The app serves a health-checked page without embedding secrets.
99. **PR #___ — `feat: add application health endpoint`** — Description: Expose minimal readiness state for deployment checks. | Related feature: Operations. | Testing: Verify healthy response and database failure behavior. | Acceptance: Endpoint reports status without disclosing environment values.
100. **PR #___ — `docs: record deployment and rollback steps`** — Description: Explain migration order, backup, and recovery procedures. | Related feature: Operations docs. | Testing: Review steps against current migration tooling. | Acceptance: Operators can identify database backup and schema rollback considerations.

### Additional independent proposals
101. **PR #___ — `feat: add reusable API error response helper`** — Description: Standardize JSON failures across endpoints. | Related feature: API consistency. | Testing: Compare status and shape across error classes. | Acceptance: Clients can depend on a safe `error` field.
102. **PR #___ — `feat: expose popular movie feed`** — Description: Add a separate popularity-focused listing for discovery. | Related feature: Popular movies. | Testing: Assert stable popularity ordering. | Acceptance: Local fallback works without provider configuration.
103. **PR #___ — `feat: add movie runtime and release metadata display`** — Description: Improve detail page scanability for core facts. | Related feature: Movie details. | Testing: Render complete and partial metadata. | Acceptance: Missing values are clearly represented.
104. **PR #___ — `feat: add user viewing history panel`** — Description: Show recently viewed titles in the signed-in profile. | Related feature: Profile. | Testing: Record views and assert ordering/ownership. | Acceptance: A user can only see their own viewing history.
105. **PR #___ — `feat: allow clearing viewing history`** — Description: Add a user-controlled history cleanup endpoint and UI. | Related feature: Privacy. | Testing: Verify only caller history is removed. | Acceptance: Clearing history does not affect ratings or watchlist.
106. **PR #___ — `feat: add favorite genre suggestions`** — Description: Offer known catalog genres when editing profile preferences. | Related feature: Profile UX. | Testing: Submit selected and empty genres. | Acceptance: Saved preferences exactly match selected values.
107. **PR #___ — `feat: add a movie-card quick-save state`** — Description: Reflect watchlist action outcome without a full page reload. | Related feature: Watchlist UX. | Testing: Add/remove and reload. | Acceptance: Buttons announce and reflect their latest state.
108. **PR #___ — `feat: add safe TMDB image fallbacks`** — Description: Keep cards and details usable when provider artwork is missing. | Related feature: Resilience. | Testing: Simulate broken poster and backdrop URLs. | Acceptance: Layout remains intact with accessible title fallback.
109. **PR #___ — `security: add bounded provider request policy`** — Description: Add controlled timeouts and clear provider failure handling. | Related feature: Reliability/security. | Testing: Simulate timeout and non-success status. | Acceptance: Requests terminate and no sensitive provider response is exposed.
110. **PR #___ — `chore: review roadmap proposals against delivered work`** — Description: Mark proposals only as actual GitHub PRs after creating them. | Related feature: Project management. | Testing: Compare repository PR history with status updates. | Acceptance: No proposal is claimed as completed without a matching real PR.
