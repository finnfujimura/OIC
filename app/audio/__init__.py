"""Audio I/O module."""

from .devices import list_devices, get_default_input, get_default_output
from .record import record_audio, record_until_release
from .play import play_wav
