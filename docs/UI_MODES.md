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

## Responsive display sizing

The React dashboard shell fills the browser viewport without a desktop-width cap. The document provides `100vh` before `100svh` for older Chromium compatibility. Large landscape displays scale the root type size using both viewport width and height; typography, panels, logos, ambient rings, and the assistant graphic use proportional/rem-based limits. Short landscape displays use compact spacing while retaining 44px-minimum buttons. Phones stack their content and may scroll vertically, without horizontal page overflow.

HDMI output pixels and CSS viewport pixels are different when browser zoom or display scaling is applied. Commission initially at 100% zoom, then check the effective viewport and actual viewing distance. The physical TV may still need overscan disabled independently.

Development changes in `apps/dashboard/src/styles.css` reach the currently connected Pi through Vite HMR. This does not deploy a release or modify HDMI modes. The legacy display and Sites build are unaffected.

### Browser verification — 2026-12-05

All three modes were checked against an isolated simulated Core (not the TV's live Core). Dashboard, ambient, and assistant fit without horizontal or vertical page overflow at 3840×2160, 1920×1080, and 1024×600. At 390×844, there is no horizontal page overflow; dashboard/assistant scroll vertically by design, while ambient fits. The 4K shell measured 3840 CSS px wide, the dashboard clock 460.8 px and ambient clock 652.8 px. These are browser viewport checks, not verification on the Pi's older Chromium or of physical TV overscan/viewing distance.

The dashboard TypeScript/Vite production build passed. No Core code was changed. Production deployment remains unapproved; these are local development edits on feature/responsive-tv-scaling.
