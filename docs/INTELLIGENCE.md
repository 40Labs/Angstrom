# Local-first intelligence foundation

Current target: Mac development, Pi 5 display and audio diagnostics. No GPU server, paid API, or additional dependencies required. The text-only Provider protocol and Router are independent of node audio and display. The mock is not an LLM.

Run from repository root with Python 3.10+:

    python -m services.intelligence.demo "Hello Angstrom"
    python -m unittest discover -s tests

Routine requests use the injected local provider when configured. If no local provider exists, cloud use requires both a policy opt-in and explicit approval of the exact text. Validation and advanced requests use the same cloud gate. Local failure does not silently escalate. The caller must obtain real user approval; the boolean is not an authentication mechanism. No automatic memory retrieval, audio upload, redaction, or tool execution exists. Do not include secrets in requests. Future adapters must enforce endpoint and credential policies.

Usage records are in memory, contain no prompt text, and record successful calls only. Missing token counts remain unknown. Persistent accounting, pricing, hard spending limits, and failed-request accounting are future work.

Next: implement a real text provider adapter (cloud or Mac-hosted local model), a core API with authentication and explicit cloud approval, and deterministic capability execution. Keep model outputs untrusted; validate actions independently. Later move inference to a Linux GPU server by configuring the provider endpoint; nodes retain local hardware control. Streaming, tool calls, speech, multi-room transport and server deployment are not implemented by this change.
