# Angstrom architecture

The bedside display is one frontend for a future shared Angstrom core. Initially all components will run on the same Pi 5, with clear boundaries so the core can later move to a central server.

## Implemented today

`apps/display/public/` contains the frontend, direct public Open-Meteo weather adapter, browser-local preferences, and cache. Calendar events are samples. A separate unverified development foundation in `services/core/` and `apps/dashboard/` provides simulated display-mode commands, typed validation, in-memory state and WebSocket snapshots. Durable storage, authenticated APIs, physical hardware, node agents and production multi-room synchronization are not implemented.

## Planned components

- Core: shared API, permissions, conversations, node registry, command handling, and durable settings.
- Integrations: read-only Google Calendar, weather, and Home Assistant device state/actions. Credentials stay server-side.
- Display: present state and submit user requests, retaining only temporary caches and local presentation settings.
- Node agent: stable node ID and room, local microphone/speaker, screen control, and device health.

Extend `services/core/` and typed contracts; add `agents/node/` when node implementation begins. A phone can be a frontend without a hardware agent; a microphone node can exist without a display.

## Synchronization contract

The core is authoritative for shared application state; Home Assistant remains authoritative for its devices. Frontends fetch a snapshot over authenticated HTTP and receive versioned updates over a WebSocket. Reconnect by fetching a fresh snapshot. Mark cached data stale/offline.

Commands use unique IDs and confirmed results to prevent duplicate execution. Do not silently queue home-control commands while offline. Brightness, volume, layout, and room assignment are per-node; calendars, permissions, and integration settings are shared.

Voice requests will carry node ID, room, verified speaker, and conversation ID. Coordinate multiple microphones to avoid duplicate interactions. Speaker verification and sensitive-action approval remain unimplemented.

Next steps: implement the core API, move weather behind it, add authenticated read-only Google Calendar, then register the first Pi node and implement synchronization. GitHub distributes code, never live calendar data or private runtime state.

## Knowledge and intelligence

Curated knowledge is authored in an access-controlled shared knowledge base, then synchronized into a validated local SQLite representation. Use exact aliases, structured queries and full-text search before optional embedding retrieval and selective AI reasoning. See [knowledge architecture](KNOWLEDGE.md). Drive knowledge cannot register tools or authorize execution; runtime policy remains in Core. No knowledge synchronization or search has yet been implemented.

## Display modes

The React development dashboard now has separate Dashboard, Ambient and Assistant layouts with reusable widgets, synthetic fixtures and a shared commissioning control surface. Core maintains distinct layout, activity and simulated power fields, with a deterministic return-to-previous-mode operation. See [UI modes](UI_MODES.md) for state contracts, scope and verification. No real TV power, voice, AI, provider-backed widgets or per-room state are implemented.

## OS commissioning constraint

The current 32-bit Pi OS is a temporary browser-only development environment. The production target remains supported 64-bit Raspberry Pi OS Desktop (ARM64), independently commissioned and verified before local deployment. Mac-to-Pi SSH has been demonstrated; browser UI and remaining hardware checks are pending. See [Pi commissioning](RASPBERRY_PI.md).
