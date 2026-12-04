import asyncio
import threading

from reachy_mini import ReachyMini, ReachyMiniApp

from reachy_smarthome.config import Config, setup_logging

STOP_POLL_S = 0.1


class ReachySmarthome(ReachyMiniApp):
    custom_app_url: str | None = None
    request_media_backend: str | None = None

    def run(self, reachy_mini: ReachyMini, stop_event: threading.Event):
        config = Config.from_env()
        log = setup_logging(config.log_level)
        log.info("Starting, phone at %s:%d", config.phone_host, config.phone_port)
        asyncio.run(run_app(reachy_mini, stop_event, config))
        log.info("Stopped")


async def run_app(reachy_mini: ReachyMini, stop_event: threading.Event, config: Config):
    while not stop_event.is_set():
        await asyncio.sleep(STOP_POLL_S)


if __name__ == "__main__":
    app = ReachySmarthome()
    try:
        app.wrapped_run()
    except KeyboardInterrupt:
        app.stop()
