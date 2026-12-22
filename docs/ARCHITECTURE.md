# Angstrom architecture

The bedside display is one frontend for a future shared Angstrom core. Initially all components will run on the same Pi 5, with clear boundaries so the core can later move to a central server.

## Implemented today

`apps/display/public/` contains the frontend, direct public Open-Meteo weather adapter, browser-local preferences, and cache. Calendar events are samples. A local audio diagnostic module exists under `agents/node/`; full node agent, core and multi-room synchronization remain unimplemented.

## Planned components

- Core: shared API, permissions, conversations, node registry, command handling, and durable settings.
- Integrations: read-only Google Calendar, weather, and Home Assistant device state/actions. Credentials stay server-side.
- Display: present state and submit user requests, retaining only temporary caches and local presentation settings.
- Node agent: stable node ID and room, local microphone/speaker, screen control, and device health.

Add `services/core/`, `agents/node/`, and shared API contracts when implementation begins. A phone can be a frontend without a hardware agent; a microphone node can exist without a display.

## Synchronization contract

The core is authoritative for shared application state; Home Assistant remains authoritative for its devices. Frontends fetch a snapshot over authenticated HTTP and receive versioned updates over a WebSocket. Reconnect by fetching a fresh snapshot. Mark cached data stale/offline.

Commands use unique IDs and confirmed results to prevent duplicate execution. Do not silently queue home-control commands while offline. Brightness, volume, layout, and room assignment are per-node; calendars, permissions, and integration settings are shared.

Voice requests will carry node ID, room, verified speaker, and conversation ID. Coordinate multiple microphones to avoid duplicate interactions. Speaker verification and sensitive-action approval remain unimplemented.

Next steps: implement the core API, move weather behind it, add authenticated read-only Google Calendar, then register the first Pi node and implement synchronization. GitHub distributes code, never live calendar data or private runtime state.

## Local audio boundary

`AudioBackend` separates PCM capture/playback from hardware. PortAudio is the initial adapter and a mock supports hardware-free tests. Device selection is per-node configuration. See [audio diagnostics](AUDIO.md). Experimental opt-in local wake scanning is available.

## Intelligence boundary

The text-only provider interface and local-first router under `services/intelligence/` can run on the current Mac or Pi. Cloud use is disabled by default and requires explicit approval; no automatic fallback on local failure. A mock supports offline development. Real model adapters, authenticated transport, persistent usage accounting and budget enforcement remain planned. Future GPU deployment changes provider placement rather than node hardware code. See [intelligence foundation](INTELLIGENCE.md).

## Speech boundary

Local Whisper.cpp and Piper adapters implement independent STT/TTS interfaces. The node voice prototype captures once, transcribes, handles basic commands and plays a response. See [voice setup](VOICE.md). No authenticated transport or live LLM integration yet.

## Dynamic voice display (experimental)

Run `python -m agents.node.voice_display --config ~/angstrom-voice.json` on the Pi instead of the static HTTP server, then open http://127.0.0.1:8080 on the Pi browser. Say Angstrom, pause until LISTENING appears, then speak. The local server exposes only the current voice state, not recordings or transcripts. It binds loopback only. Standby scans two-second audio chunks with Whisper, not a dedicated wake-word model; latency, missed words at chunk boundaries and CPU load are expected limitations. Capture pauses during inference and playback. The animation is decorative, not a live waveform. No automatic boot, remote access or production wake-word accuracy yet. Stop with Ctrl+C. Hardware validation pending.
