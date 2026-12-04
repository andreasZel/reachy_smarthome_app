import numpy as np


class FakeMedia:
    def __init__(self, audio_chunks: list | None = None, frames: list | None = None, samplerate: int = 16000, channels: int = 2):
        self.audio_chunks = list(audio_chunks or [])
        self.frames = list(frames or [])
        self.samplerate = samplerate
        self.channels = channels
        self.recording = False

    def start_recording(self):
        self.recording = True

    def stop_recording(self):
        self.recording = False

    def get_audio_sample(self):
        return self.audio_chunks.pop(0) if self.audio_chunks else None

    def get_input_audio_samplerate(self) -> int:
        return self.samplerate

    def get_input_channels(self) -> int:
        return self.channels

    def get_frame(self):
        return self.frames.pop(0) if self.frames else None

    def get_frame_jpeg(self):
        frame = self.get_frame()
        return None if frame is None else b"\xff\xd8fake\xff\xd9"


class FakeRobot:
    """Mimics the ReachyMini methods the app uses; positions in radians."""

    def __init__(self, media: FakeMedia | None = None):
        self.media = media or FakeMedia()
        self.commanded_antennas = [0.0, 0.0]
        self.present_antennas = [0.0, 0.0]
        self.calls: list[tuple] = []

    def goto_target(self, head=None, antennas=None, duration: float = 0.5, method=None, body_yaw=None):
        self.calls.append(("goto_target", antennas, duration))
        if antennas is not None:
            self.commanded_antennas = [float(a) for a in np.asarray(antennas)]
            self.present_antennas = list(self.commanded_antennas)

    def set_target(self, head=None, antennas=None, body_yaw=None):
        self.calls.append(("set_target", antennas))
        if antennas is not None:
            self.commanded_antennas = [float(a) for a in np.asarray(antennas)]
            self.present_antennas = list(self.commanded_antennas)

    def get_present_antenna_joint_positions(self) -> list[float]:
        return list(self.present_antennas)

    def touch(self, delta_rad: float, index: int = 0):
        self.present_antennas[index] = self.commanded_antennas[index] + delta_rad
