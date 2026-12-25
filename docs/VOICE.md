# Local voice setup

Python 3.10+ on 64-bit Raspberry Pi OS or macOS. Follow AUDIO.md for PortAudio and the Python environment. Install whisper.cpp from https://github.com/ggml-org/whisper.cpp using its build instructions (whisper-cli executable). Download the English base model using its model download script. Install Piper from https://github.com/OHF-Voice/piper1-gpl (pip install piper-tts in the active venv if supported); download en_US-reza_ibrahim-medium.onnx and its matching .onnx.json from the Piper voice collection. Keep binaries and model files outside Git. Review upstream engine and voice licenses before redistribution. Verify CLI flags with --help; versions are not pinned yet.

From the repository root:

    python -m unittest discover -s tests
    python -m agents.node.voice --mock
    python -m agents.node.audio_cli devices
    cp agents/node/voice.example.json ~/angstrom-voice.json

Edit the private JSON with absolute model and executable paths and unique actual input/output device names. Use the ReSpeaker USB input and output, and connect a compatible powered speaker to its audio jack. Start at low volume. Verify the processed mono channel and native sample rates using AUDIO.md. If playback rejects Piper's format, set audio.output_rate and audio.output_channels to supported values (e.g. 48000 and 2 if verified). Capture supports mono/stereo conversion to 16 kHz mono; do not mix raw array channels with processed channels. Select processed mono via firmware/OS. Linear resampling is a diagnostic baseline, not high-quality anti-aliased conversion.

    python -m agents.node.voice --config ~/angstrom-voice.json --seconds 5

Speak after Listening appears. The command records once, transcribes locally, responds to time/greeting or echoes other text, synthesizes and plays once, then exits. No LLM or network calls or tool execution in the one-shot CLI. Temporary WAV and transcript files are deleted on normal completion or handled exceptions; terminal output contains transcripts. Mock mode uses synthetic audio and fixed transcription, not real recognition. Hardware and real engine acceptance remain required. Test silence, greetings, time, playback, and latency at different distances. Do not assume echo cancellation until verified. 

## Dynamic voice display (experimental)

Run `python -m agents.node.voice_display --config ~/angstrom-voice.json` on the Pi instead of the static HTTP server, then open http://127.0.0.1:8080 on the Pi browser. Say Angstrom, pause until LISTENING appears, then speak. The local server exposes only the current voice state, not recordings or transcripts. It binds loopback only. Standby scans two-second audio chunks with Whisper, not a dedicated wake-word model; latency, missed words at chunk boundaries and CPU load are expected limitations. Capture pauses during inference and playback. The animation is decorative, not a live waveform. No automatic boot, remote access or production wake-word accuracy yet. Stop with Ctrl+C. Hardware validation pending.
