import logging
import os
from dataclasses import dataclass, fields
from typing import Mapping

ENV_PREFIX = "REACHY_"


@dataclass(frozen=True)
class Config:
    phone_host: str = "127.0.0.1"
    phone_port: int = 8765
    reconnect_max_delay_s: float = 10.0
    antenna_touch_threshold_rad: float = 0.3
    antenna_debounce_s: float = 0.15
    antenna_settle_s: float = 0.5
    silence_rms: float = 0.01
    silence_duration_s: float = 1.0
    no_speech_timeout_s: float = 5.0
    reply_timeout_s: float = 15.0
    log_level: str = "INFO"

    @classmethod
    def from_env(cls, environ: Mapping[str, str] | None = None) -> "Config":
        environ = os.environ if environ is None else environ
        values = {}
        for field in fields(cls):
            raw = environ.get(ENV_PREFIX + field.name.upper())
            if raw is None or raw == "":
                continue
            caster = field.type if field.type in (int, float) else str
            try:
                values[field.name] = caster(raw)
            except ValueError as err:
                raise ValueError(f"{ENV_PREFIX}{field.name.upper()}={raw!r}: expected {caster.__name__}") from err
        return cls(**values)


def setup_logging(level: str) -> logging.Logger:
    logging.basicConfig(level=level.upper(), format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    return logging.getLogger("reachy_smarthome")
