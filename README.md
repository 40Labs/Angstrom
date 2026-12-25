# Angstrom

An open-source 40Labs smart lab and home automation assistant platform, beginning with a bedside display on a Raspberry Pi 5 and a 7-inch 1024 × 600 touchscreen.

## Repository structure

```text
Angstrom/
├── apps/display/public/    # Frontend HTML, CSS, JavaScript, and logo assets
├── docs/
│   ├── ARCHITECTURE.md     # Current and planned core/node structure
│   ├── BRAND.md            # 40Labs visual foundation
│   └── RASPBERRY_PI.md     # Display testing and updates
├── scripts/build.py        # Generates dist/ for hosting
├── .openai/hosting.json     # Existing Sites preview identity
├── .gitignore
├── AGENTS.md
└── README.md
```

## Run locally

From the repository root:

```bash
python3 -m http.server 8080 --bind 127.0.0.1 --directory apps/display/public
```

Open http://127.0.0.1:8080 in your browser. No frontend dependencies or build are needed for local development.

## Current functionality

- Live device-local clock and date, defaulting to AM/PM and Fahrenheit.
- Live Open-Meteo weather for Vestal, NY 13850; hourly forecast, highs/lows, feels-like temperature, 15-minute refresh, and stale/cache states.
- Sample calendar layout with day navigation and event details.
- Night-mode visual dimming, fullscreen control, responsive layout, and saved local preferences.

Google Calendar access in the chat is separate from this app. The display does not yet have an authenticated calendar integration. A local node audio diagnostic foundation is available; full node agents, core services, multi-room synchronization, continuous voice, automatic boot, and physical backlight control remain planned.

See [architecture](docs/ARCHITECTURE.md), [branding](docs/BRAND.md), and [Pi setup](docs/RASPBERRY_PI.md).

## Build for Sites

```bash
python3 scripts/build.py
```

This copies frontend source into generated `dist/`, matching `.openai/hosting.json`. Run before packaging a Sites deployment. Preserve the existing Site project ID. Building alone does not publish.

## GitHub

Repository: https://github.com/40Labs/Angstrom

The authoring checkout uses `upstream` for 40Labs/Angstrom and `origin` for the johnpforte/Angstrom fork, separate from the Sites publishing workflow. Source changes can be pushed to the fork and proposed to upstream through pull requests. The Raspberry Pi should pull merged updates from the 40Labs repository.

Never commit account tokens, passwords, `.env` files, or private runtime/provider data. GitHub transfers code; the future core will synchronize live application state.

## Audio diagnostics

See [node audio setup and hardware acceptance tests](docs/AUDIO.md).

## Intelligence foundation

Run `python -m services.intelligence.demo "Hello Angstrom"` for an offline mock demonstration (Python 3.10+). See [intelligence architecture](docs/INTELLIGENCE.md). Real LLM providers and core integration remain planned.

## Local voice prototype

See [Whisper.cpp and Piper setup](docs/VOICE.md). A manually triggered local voice loop and mock mode are available; real hardware and engine acceptance are pending.

## Dynamic voice display (experimental)

Run `python -m agents.node.voice_display --config ~/angstrom-voice.json` on the Pi instead of the static HTTP server, then open http://127.0.0.1:8080 on the Pi browser. Say Angstrom, pause until LISTENING appears, then speak. The local server exposes only the current voice state, not recordings or transcripts. It binds loopback only. Standby scans two-second audio chunks with Whisper, not a dedicated wake-word model; latency, missed words at chunk boundaries and CPU load are expected limitations. Capture pauses during inference and playback. The animation is decorative, not a live waveform. No automatic boot, remote access or production wake-word accuracy yet. Stop with Ctrl+C. Hardware validation pending.

## Engineering baseline and integration gate

See [December project baseline](docs/PROJECT_BASELINE.md) for current deliverables, requirements, acceptance and distributed upgrade path. This static voice prototype must be reconciled with the separate React/FastAPI foundation PR #3 before release. No merge or production deployment is implied.
