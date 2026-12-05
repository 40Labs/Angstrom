# Angstrom development foundation

The existing static display in `apps/display/public` and Sites build remain unchanged. The new React dashboard is a separate development surface; port its tested widgets incrementally, keeping the 40Labs visual foundation.

## Run on your Mac (two terminals from repository root)

Terminal 1 — Python 3.11+:

```bash
cd services/core
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[test]'
python -m uvicorn angstrom.main:app --reload --host 127.0.0.1 --port 8001
```

Terminal 2 — Node 22 LTS (or compatible supported version):

```bash
cd apps/dashboard
npm install
npm run dev
```

Open http://localhost:5173. Change a mode and watch the Core revision increase in two browsers. Change the React component and observe Vite HMR. For Pi preview, run `npm run dev -- --host 0.0.0.0` on a trusted private LAN, restrict access using the Mac firewall/network, then open http://MAC_LAN_IP:5173 in Chromium. Do not expose this server to the internet. It is unauthenticated and intentionally only simulates state. No real hardware, private data, credentials, or privileged tools may be added without authentication and policy enforcement.

## Tests and build

```bash
cd services/core
source .venv/bin/activate
python -m pytest
```

```bash
cd apps/dashboard
npm install
npm run build
```

Commit a generated package-lock.json after the first successful install; use npm ci subsequently. Pin Python dependency resolutions after verifying on macOS and ARM Linux. To test locally serving a compiled dashboard, set ANGSTROM_UI_DIST to the absolute apps/dashboard/dist path and start the Core on loopback without --reload. Production service provisioning is future work.

## Development boundaries

- GitHub is source control. Work on feature branches, review and merge only after tests.
- Vite HMR updates source presentation; WebSockets send authoritative state snapshots. The current server provides a fresh snapshot on reconnect, not a durable event log.
- Native Core executes validated allowlisted commands. AI may later propose commands; it must not bypass validation or permissions.
- This version is in-memory and simulated only. No authentication, production security policy, durable storage, actual TV control, voice, Google APIs, MCP, or Codex automation yet.
- Never copy Mac virtual environments to Pi. Install platform-specific dependencies separately.
- Keep private runtime configuration and secrets out of Git; retain the original Sites build and identity.
- Future Codex jobs use isolated worktrees, approved paths and commands, test results and explicit deployment approval. Worktrees are not security sandboxes.

Traceability: M02-T03 through T06 (prototype), M05-T01 through T04 and T06 (prototype), ARC-001 and ARC-003 (limited proof of concept). Hardware and production acceptance remain unverified.

## Display mode commissioning

See [UI modes](UI_MODES.md). The three distinct layouts share the same local Core. Mode controls and simulated assistant/power controls are development-only. All provider data is labeled sample. Test the independent state axes and return behavior before merging.

## Temporary commissioning OS

The current Pi may act as a browser-only development client on its existing 32-bit OS. SSH is connected; migration to a supported 64-bit Raspberry Pi OS Desktop is an outstanding M01-T01 requirement before production commissioning. See [Pi commissioning](RASPBERRY_PI.md) for remote Chromium launch and migration checks.
