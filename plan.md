# Plan: Reachy Mini smart home app

The spec is in `HANDOFF.md`, including the robot ↔ phone protocol. This file tracks progress across sessions.

## Next task
**#3 Antenna touch detection**, on branch `feat/3-antenna-touch` (needs the robot)

## Session workflow
1. Read this file, then the issue: `node scripts/github.mjs issue view <n>`
2. `git checkout master && git pull`, then `git checkout -b feat/<n>-<slug>`
3. Set the task to `in progress` here, and tick its checklist as you go
4. Commit with files staged by path (never `.env`). The hook adds `[<n>]`
5. Push, then `node scripts/github.mjs pr create --head feat/<n>-<slug> --title "..." --body-file <file>`. Put `Closes #<n>` in the body
6. Set the task to `done`, update **Next task**, and add any decisions below

One-time setup per clone: `git config core.hooksPath .githooks`. Put `G_TOKEN` in `.env`.

## Tasks
| # | Task | Branch | Status |
|---|---|---|---|
| 1 | Project bootstrap: GitHub script, hooks, plan | `feat/1-bootstrap` | done |
| 2 | App scaffold and configuration | `feat/2-app-scaffold` | done |
| 3 | Antenna touch detection (raised and lowered poses) | `feat/3-antenna-touch` | todo |
| 4 | Audio capture, PCM conversion and silence detection | `feat/4-audio-capture` | todo |
| 5 | WebSocket client and mock phone server | `feat/5-websocket-client` | todo |
| 6 | State machine: Idle, Listening, Waiting with timeouts | `feat/6-state-machine` | todo |
| 7 | Frame capture on `capture_frames` | `feat/7-frame-capture` | todo |
| 8 | Notes streaming | `feat/8-notes-streaming` | todo |
| 9 | Deploy to Reachy Mini Wireless | `feat/9-deploy` | todo |
| 10 | Integration test with the phone app | `feat/10-phone-integration` | todo |

## Target layout
```
reachy_smarthome/            # daemon runs python -m reachy_smarthome.main
  main.py      ReachyMiniApp subclass, wires everything
  config.py    phone host/port, thresholds, timeouts (env + defaults)
  antenna.py   TouchDetector
  audio.py     to_pcm16, EnergyVad
  frames.py    frame -> JPEG bytes
  protocol.py  message types, JSON encode/decode
  client.py    PhoneClient with reconnect
  states.py    Idle / Listening / Waiting / Notes
tests/         pytest, FakeRobot
tools/mock_phone.py   mock phone WebSocket server for the PC
```

## Checklists

### 1. Project bootstrap
- [x] `scripts/github.mjs` (issue create/list/view/close/comment, pr create/list/view)
- [x] `core.hooksPath` set to `.githooks`
- [x] Issues #1–#10 created
- [x] `plan.md`; `CLAUDE.md` points here; Python entries added to `.gitignore`

### 2. App scaffold and configuration
- [x] `reachy-mini-app-assistant create` (SDK 1.15.1); settings web UI removed (`custom_app_url = None`)
- [x] Add `websockets`, `numpy` and dev `pytest` to `pyproject.toml`
- [x] `config.py` with `REACHY_*` env overrides, plus logging
- [x] `run()` idles until `stop_event`; `reachy-mini-app-assistant check` passes
- [ ] Start on the robot or in simulation and stop cleanly (not run: no robot or simulator on the PC; do it in #3)
- [x] `tests/` with a FakeRobot

### 3. Antenna touch detection
- [ ] Find the SDK call that reads the present antenna positions
- [ ] `TouchDetector`: threshold ~0.3 rad, debounce, cooldown, ignore while moving
- [ ] Robot test script for the raised and lowered poses
- [ ] Unit tests; record the tuned values below

### 4. Audio capture
- [ ] `to_pcm16`: float32 `(n, 2)` to mono s16le, with empty chunks handled
- [ ] Check the sample rate and channel count with the SDK getters
- [ ] `EnergyVad` (speech start, silence end)
- [ ] Record-to-WAV script, then listen to the result
- [ ] Unit tests

### 5. WebSocket client
- [ ] `protocol.py` constants and encode/decode
- [ ] `PhoneClient` with reconnect and backoff
- [ ] `tools/mock_phone.py` (logs, saves audio and JPEGs, sends commands from stdin)
- [ ] Tests; the client survives a mock restart

### 6. State machine
- [ ] Idle → Listening (`command_start`, audio, `command_end` on silence) → Waiting
- [ ] Waiting: `idle` or `error` returns to Idle
- [ ] Timeouts for no speech and no reply; error movement
- [ ] A lost connection returns to Idle safely
- [ ] Transition tests with FakeRobot and a fake client

### 7. Frame capture
- [ ] `get_frame()` to JPEG, with the BGR/RGB order checked
- [ ] `capture_frames {count}` sends `count` JPEGs, then `frames_done`
- [ ] Missing frames handled; the mock saves viewable JPEGs

### 8. Notes streaming
- [ ] `start_stream`: antennas down, stream audio
- [ ] A touch in Notes sends `stop_requested`
- [ ] `stop_stream`: antennas up, back to Waiting
- [ ] Antennas are down only while audio is being sent
- [ ] Tests

### 9. Deploy
- [ ] Deploy script (scp + `/venvs/apps_venv/bin/pip install`)
- [ ] Config on the robot; change the default SSH password
- [ ] README: setup, deploy, logs, start and stop

### 10. Phone integration
- [ ] Exercise every protocol message with the real phone
- [ ] Tune thresholds and timeouts; record them below
- [ ] Fix protocol mismatches in both repos

## Decisions
- 2026-12-05: Use `plan.md` instead of `Tasks.md` as the progress file.
- 2026-12-05: GitHub access goes through `scripts/github.mjs` (Node 22 `fetch`, `G_TOKEN` from `.env`), because `gh` is not installed.
- 2026-12-05: Concurrency: `run()` starts `asyncio.run()`, blocking SDK calls go through `asyncio.to_thread`, and the loop polls `stop_event`.
- 2026-12-05: SDK 1.15.1 has `reachy_mini.get_present_antenna_joint_positions()`, which returns `[right, left]` in rad. #3 uses it.
- 2026-12-05: In SDK 1.15.1, `media.get_frame()` returns BGR, and `media.get_frame_jpeg()` returns JPEG bytes directly. #7 should try `get_frame_jpeg()` first.
- 2026-12-05: Config is set with `REACHY_<FIELD>` env vars (see `reachy_smarthome/config.py`).
- 2026-12-05: On Windows, run `reachy-mini-app-assistant check` with `PYTHONUTF8=1`. Otherwise it crashes reading README.md with the system codepage (an SDK bug).
- 2026-12-05: Local dev: `python -m venv .venv`, then `.venv/Scripts/pip install -e .[dev]`, then `.venv/Scripts/python -m pytest`.

## Tuned values
_(filled in by #3, #4 and #10)_
