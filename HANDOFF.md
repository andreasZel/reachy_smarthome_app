# Handoff: Reachy Mini app (Python)

## Project
Affective computing class project. The user touches an antenna and speaks. A separate Android app does speech-to-text, routing, mood detection, music and transcription. This repo only senses and reacts. Assumes Reachy Mini Wireless.

## This repo does
- `ReachyMiniApp` with `run()`: antenna trigger, audio recording, camera frames, antenna poses
- WebSocket client to the phone
- No models, no routing, no MCP server

## States
| State | Behaviour | Leaves when |
|---|---|---|
| Idle | watch antennas | touch -> Listening |
| Listening | send `command_start`, audio, then `command_end` on silence | -> Waiting |
| Waiting | answer `capture_frames` with JPEGs and `frames_done` | `start_stream` -> Notes; `idle` or `error` -> Idle |
| Notes | antennas down, stream audio | touch -> send `stop_requested`; `stop_stream` -> antennas up, Waiting |

Add timeouts (no speech, no reply), reconnect on a dropped connection, and a visible error movement. Never show antennas down unless audio is being sent.

## Details
- Trigger: antenna position differs from the commanded pose by a threshold (start near 0.3 rad), with debounce; ignore while antennas are moving
- Audio: the SDK gives 2-channel float32 at 16 kHz; convert before sending. A chunk may be empty
- Silence detection: start with an energy threshold
- Config: phone address, port, thresholds
- Create with `reachy-mini-app-assistant create`, add dependencies (`websockets`) to `pyproject.toml`
- Deploy: copy to `pollen@reachy-mini.local`, install with `/venvs/apps_venv/bin/pip`
- Change the default SSH password

## Build order
1. Antenna touch detection, in both raised and lowered poses (unconfirmed, test first)
2. Record a clip to a WAV file and listen to it
3. WebSocket client, tested against a small mock server on the PC
4. Frame capture
5. Notes streaming
6. Test with the phone app

## Working preferences
Prefer minimal, targeted changes. Check current SDK docs before using any API named here.

## Robot <-> phone protocol (shared: keep identical in both repos)
- One WebSocket. Phone is the server, robot is the client; address and port are configurable
- Text messages are JSON `{"type": "...", ...}`; binary messages are audio or JPEG
- A binary message is audio after `command_start` or `start_stream`, and a JPEG after `capture_frames`
- Audio: 16 kHz, mono, 16-bit little-endian PCM

| Direction | Type | Meaning |
|---|---|---|
| Robot -> phone | `command_start` | command audio follows |
| Robot -> phone | `command_end` | command finished (silence) |
| Robot -> phone | `frames_done` | all requested frames sent |
| Robot -> phone | `stop_requested` | antenna touched during notes |
| Phone -> robot | `capture_frames` `{count}` | send JPEG frames |
| Phone -> robot | `start_stream` | stream audio until `stop_stream` |
| Phone -> robot | `stop_stream` | stop streaming |
| Phone -> robot | `error` `{message}` | show failure, return to idle |
| Phone -> robot | `idle` | request finished |
