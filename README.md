---
title: Reachy Smarthome
emoji: 👋
colorFrom: red
colorTo: blue
sdk: static
pinned: false
short_description: Antenna-triggered voice and camera sensing for a phone assistant
tags:
 - reachy_mini
 - reachy_mini_python_app
---

# Reachy Smarthome

A Reachy Mini Wireless app. It senses touch, voice and camera input and reacts with its antennas; the Android phone app does the processing. See `HANDOFF.md` for the spec and protocol, and `plan.md` for progress.

## Development
```
python -m venv .venv
.venv/Scripts/pip install -e .[dev]
.venv/Scripts/python -m pytest
.venv/Scripts/reachy-mini-app-assistant check .
```

## Configuration
Environment variables with the `REACHY_` prefix override the defaults in `reachy_smarthome/config.py`, e.g. `REACHY_PHONE_HOST`, `REACHY_PHONE_PORT`, `REACHY_ANTENNA_TOUCH_THRESHOLD_RAD`, `REACHY_LOG_LEVEL`.
