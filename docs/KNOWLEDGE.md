# Knowledge architecture (proposed)

The application separates authoring, representation, retrieval and action execution.

## Authority and storage

- An access-controlled shared knowledge base contains curated entities, aliases, relationships, facts, intent candidates and source references.
- Git owns software schemas, tool definitions, validation, permissions, and versioned procedures. Never commit private knowledge records or credentials.
- Core owns runtime state, private episodic memory, and local indexes. Use SQLite and FTS5 initially; optional local embedding search later. A separate graph/vector database is not an MVP requirement.
- Context (room, session, device, authenticated actor) is runtime data; it is not automatically synchronized. Personal conversation history stays local by default, with explicit opt-in for sharing.

## Proposed logical schema

| Record | Required fields |
| --- | --- |
| Entity | id, canonical_name, type, description, scope, review_status, source_id |
| Alias | id, phrase, entity_id, scope, review_status, source_id |
| Relationship | id, subject_id, predicate, object_id, state, review_status, source_id |
| Intent candidate | id, example, canonical_tool_candidate, class, entity_context, implementation_state, review_status, source_id |
| Fact | id, entity_id, assertion, state, review_status, source_id, updated_at |
| Source | id, title, locator, status |
| Change | id, timestamp, operation, actor, source_version |

Stable IDs, explicit proposed/approved/retired lifecycle, source provenance and scope. Only approved records are eligible for retrieval. Keep implementation state separate from semantic mapping. Never reuse deleted IDs. Dates and source-version tokens must be recorded by the importer.

## Planned sync and retrieval

1. Use a restricted read-only connector to fetch allowlisted knowledge sources.
2. Stage and validate: schema, unique IDs, allowed predicates, foreign keys, review status, scope and conflicts. Quarantine invalid snapshots; preserve last known good index.
3. Atomically activate a versioned local SQLite snapshot and rebuild search indexes. Track deletions and propagate them to derived indexes.
4. Resolve exact scoped aliases first, then structured queries and FTS5/fuzzy search. Later use local embeddings for semantic retrieval and an optional AI provider for ambiguous requests.
5. Supply only relevant authorized context to AI; retain source IDs and distinguish proposed/planned facts from verified facts.
6. Treat all retrieved content as untrusted data. Intent candidates do not register tools or authorize actions. Validate proposed tool arguments and permissions against code-owned policy; require clarification or explicit approval where appropriate.

No automatic promotion of model-generated memories. No secrets, raw audio, employer data or sensitive personal context in the shared base. No unrestricted access to Drive.

Traceability: M07 (local storage), M10 (scoped shared documents), M12 (intent routing), M20 (persistent memory and retrieval), ARC-001/003/008/009/011. This is a design baseline, not an implemented integration.
