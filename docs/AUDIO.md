# Node audio foundation

The local node owns microphone and speaker access. The core and future speech services consume PCM through AudioBackend, not a vendor SDK. PortAudio supports ordinary USB audio devices on Linux and macOS; MockBackend allows development without hardware. This is a diagnostic foundation, not an always-listening assistant.

## Setup (64-bit Raspberry Pi OS)

From repository root:
```bash
sudo apt install python3-venv libportaudio2
python3 -m venv .venv
source .venv/bin/activate
pip install -r agents/node/requirements.txt
python -m unittest discover -s tests
python -m agents.node.audio_cli --mock record /tmp/angstrom-mock.wav --seconds 2
python -m agents.node.audio_cli devices
```

On macOS install PortAudio with Homebrew if needed. Microphone permission may be required for the terminal.

## ReSpeaker XVF3800 USB arrival checklist

Connect the USB data cable, enumerate devices, then copy agents/node/audio.example.json to a private location such as ~/angstrom-audio.json. Set input_device and output_device to unique case-insensitive device-name substrings from the listing (or numeric indices for temporary diagnostics). Null uses the OS default. Select the processed mono input if exposed by the installed firmware; verify the channel mapping and supported sample rate. If 16 kHz is rejected, try the device's advertised default rate and supported channel count. Optional mono/stereo linear conversion is available for the voice prototype; raw array channel extraction is not implemented.

```bash
python -m agents.node.audio_cli --config ~/angstrom-audio.json record /tmp/angstrom-test.wav --seconds 5
python -m agents.node.audio_cli --config ~/angstrom-audio.json play /tmp/angstrom-test.wav
python -m agents.node.audio_cli --config ~/angstrom-audio.json tone
```

Use a new recording path each time. Keep recordings outside Git; delete them after testing. Start with low speaker volume. The array is a microphone and audio interface, not necessarily a built-in loudspeaker; attach a compatible powered speaker to its audio output if needed. For echo cancellation, route playback through the device's supported reference path and verify firmware behavior; HDMI playback may not provide a reference. Do not assume advertised five-meter pickup is guaranteed.

Test speech at 1, 3 and 5 meters, quiet and with TV audio, record peak/RMS and listen for clipping or distortion. Test unplug/replug and switching to another USB microphone by editing only the local config. Missing or ambiguous explicitly selected devices fail rather than silently recording another microphone. No automatic reconnect, wake word, speech recognition, LED control, direction-of-arrival, or network audio streaming yet.

Future work: streaming capture, wake word, STT/TTS, node identity and authenticated core transport. Keep these separate from device adapters. Never commit recordings or private configuration.

See [local voice setup](VOICE.md) for the manually triggered speech loop.
