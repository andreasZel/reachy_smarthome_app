import pytest

from reachy_smarthome.config import Config


def test_defaults_without_env():
    config = Config.from_env({})
    assert config.phone_port == 8765
    assert config.antenna_touch_threshold_rad == 0.3


def test_env_overrides_and_casts():
    config = Config.from_env({"REACHY_PHONE_HOST": "192.168.1.20", "REACHY_PHONE_PORT": "9000", "REACHY_SILENCE_RMS": "0.05"})
    assert config.phone_host == "192.168.1.20"
    assert config.phone_port == 9000
    assert config.silence_rms == 0.05


def test_empty_env_value_keeps_default():
    assert Config.from_env({"REACHY_PHONE_PORT": ""}).phone_port == 8765


def test_invalid_value_names_variable():
    with pytest.raises(ValueError, match="REACHY_PHONE_PORT"):
        Config.from_env({"REACHY_PHONE_PORT": "abc"})
