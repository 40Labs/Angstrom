# Angstrom display architecture

M04-T02 through T06, M05 and M06 foundation. These are development layouts, not commissioned hardware.

## Modes

- Dashboard: normal information density; reusable clock, weather, calendar, project, and room cards.
- Ambient: low-distraction clock, sample temperature and alarm. CSS changes only, not physical backlight control.
- Assistant: orbital activity indicator, sample conversation and example result/action region. Future voice/text/document/Codex adapters populate this view.
- Shared header and commissioning controls show connectivity, revision, activity and simulated power. Keep development controls available even in simulated standby/off so the preview can be restored.

All non-clock domain data is synthetic and labeled. No personal data, real API calls, voice capture, AI or hardware control. Real clock uses the browser's local time. The original static dashboard and Sites build are unchanged. Original emblem/wordmark assets are reused, not redesigned.

## State contract

Core owns the authoritative in-memory snapshot: display_mode, return_mode, assistant_state, display_power, revision, room, hardware=simulated. Layout, assistant activity and simulated power are separate. Switching to assistant remembers the last non-assistant layout. Finishing resets activity to idle and restores that layout if still in assistant mode. Explicit mode changes and power changes do not silently alter activity. Power changes do not turn the real TV off.

The development-only native tools are display.set_mode, display.set_power, assistant.demo_transition and assistant.finish. The assistant lifecycle allows idle → listening → thinking → speaking → idle, cancellation to idle, failure to error and retry from error or speaking. Invalid transitions reject with HTTP 409. Unknown tools reject with 404, invalid arguments with 422. Idempotent requests do not increment revisions. All clients receive snapshots via WebSocket; reconnect receives a fresh snapshot. No persisted sessions, production authentication, per-node state or real command approval yet.

## Verification plan

1. Run backend tests and frontend build.
2. Open two browsers; select each layout and verify both update, with no reload.
3. Start in ambient, switch to assistant, simulate listening/thinking/speaking, finish, and verify ambient restored.
4. Change simulated power while assistant active; verify activity and layout preserved. Restore simulated on.
5. Disconnect Core and verify stale indicator and disabled commands. Restart and verify a fresh snapshot.
6. Inspect 1920×1080, 1024×600, 390px phone viewports. Verify readability, keyboard navigation, no overflow, and sample labels.
7. Verify actual TV on Pi separately; no physical control until authenticated device adapters and permission checks are implemented.

Future: provider-backed widgets, client/room profiles, automatic inactivity/bedtime policies, actual wake word events, real result/document views, production authorization, per-room state and hardware control. Do not automatically wake or power off the physical display until policy and hardware tests are approved.
