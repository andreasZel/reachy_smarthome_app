import asyncio
import threading

from reachy_smarthome.config import Config
from reachy_smarthome.main import run_app
from tests.fake_robot import FakeRobot


def test_run_app_returns_when_stop_event_set():
    stop_event = threading.Event()
    threading.Timer(0.2, stop_event.set).start()
    asyncio.run(asyncio.wait_for(run_app(FakeRobot(), stop_event, Config()), timeout=2))
    assert stop_event.is_set()
