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

Google Calendar access in the chat is separate from this app. The display does not yet have an authenticated calendar integration. The separate development foundation in `services/core/` and `apps/dashboard/` introduces an in-memory simulated Core, validated native commands, REST/WebSocket state and a React/Vite dashboard. It is not a verified production build. Node agents, durable state, authentication, voice, physical control and Google integrations remain planned.

See [architecture](docs/ARCHITECTURE.md), [branding](docs/BRAND.md), and [Pi setup](docs/RASPBERRY_PI.md).

## Core development preview

See [development setup](docs/DEVELOPMENT.md) for Python and Node prerequisites, local testing, and live Mac-to-Pi preview. The legacy display and existing Sites build remain independent.

See [knowledge architecture](docs/KNOWLEDGE.md) for the planned curated knowledge import and local retrieval model.

## Build for Sites

```bash
python3 scripts/build.py
```

This copies frontend source into generated `dist/`, matching `.openai/hosting.json`. Run before packaging a Sites deployment. Preserve the existing Site project ID. Building alone does not publish.

## GitHub

Repository: https://github.com/40Labs/Angstrom

Use feature branches in the official 40Labs repository and review changes through pull requests. The personal fork remains an optional contributor workflow. Keep Sites publishing independent. Deploy approved releases to the Raspberry Pi; do not deploy arbitrary branch updates automatically.

Never commit account tokens, passwords, `.env` files, or private runtime/provider data. GitHub transfers code; the future core will synchronize live application state.
