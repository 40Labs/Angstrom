# Raspberry Pi display commissioning

## OS migration (M01-T01)

Development is temporarily permitted on the currently booted 32-bit Raspberry Pi OS (reported armv7l, Linux 5.15 kernel dated 2022). Mac-to-Pi SSH and HDMI desktop display have been observed. Hardware model, OS release, audio, CEC, and actual UI rendering still require verification. This is not an accepted production image.

Before production commissioning, back up required files and configuration, install a supported 64-bit Raspberry Pi OS Desktop image on appropriate storage using Raspberry Pi Imager, verify hardware compatibility, restore restricted SSH access and confirm `uname -m` reports aarch64 and `getconf LONG_BIT` reports 64. Recheck HDMI resolution/audio, browser compatibility, CEC and service startup. Do not overwrite the current installation until backups and migration are approved.

## Development: Mac hosts the application

Run the Core and Vite frontend on the Mac as described in [DEVELOPMENT.md](DEVELOPMENT.md). Use the Vite Network URL on a trusted LAN; the Pi needs only a logged-in graphical desktop and Chromium. No repository, Python or Node installation on the Pi is required for this preview.

From an SSH session as the same user logged into the older X11 desktop:

```bash
DISPLAY=:0 chromium-browser --kiosk http://MAC_LAN_IP:5173
```

If the executable is named chromium, substitute it. Close an existing browser first if necessary. This assumes X11 on display :0 and appropriate desktop session permissions; if the launch fails, open the URL from the Pi desktop or inspect the session. For a newer Wayland desktop, use the local desktop or configure kiosk startup within that session rather than assuming DISPLAY=:0. Do not run the browser as root.

Check 1920 × 1080 initially, then native 4K if supported; check 1024 × 600 and mobile layouts too. Record actual output resolution, browser zoom and viewing distance. Verify mode switching, stale state behavior, two-client synchronization and HMR by saving a source file on the Mac. Do not mark these tests passed until observed.

## Legacy standalone display (optional)

The original static display remains a separate local preview. For this optional workflow, clone the public repository to the Pi and run:

```bash
git clone https://github.com/40Labs/Angstrom.git ~/angstrom
cd ~/angstrom
python3 -m http.server 8080 --bind 127.0.0.1 --directory apps/display/public
```

Open http://127.0.0.1:8080 in Chromium. Weather requires internet; calendar entries are samples. This is not the React/Core preview.

## Production target

Install the tested ARM64 release locally on the Pi with separate dependencies, runtime data, credentials and service supervision. The Mac must not be required for essential operation. Use approved releases, not arbitrary branch pulls. Keep secrets and private configuration outside Git. No automatic startup or real hardware control is implemented yet.
