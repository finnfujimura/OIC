"""Whisper.cpp subprocess wrapper for speech-to-text."""

import subprocess
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from app import config
from app.util.log import debug, info, error


@dataclass
class STTResult:
    """Result from speech-to-text transcription."""

    transcript: str
    time_ms: float
    success: bool
    error: Optional[str] = None


def transcribe(wav_path: Path) -> STTResult:
    """
    Transcribe a WAV file using whisper.cpp.

    Args:
        wav_path: Path to 16kHz mono WAV file

    Returns:
        STTResult with transcript and timing metrics
    """
    if not wav_path.exists():
        return STTResult(
            transcript="",
            time_ms=0,
            success=False,
            error=f"WAV file not found: {wav_path}",
        )

    model_path = Path(config.WHISPER_MODEL)
    if not model_path.exists():
        return STTResult(
            transcript="",
            time_ms=0,
            success=False,
            error=f"Whisper model not found: {model_path}. Download with scripts/download_models.sh",
        )

    cmd = [
        config.WHISPER_CPP_PATH,
        "-m", str(model_path),
        "-f", str(wav_path),
        "--no-timestamps",
        "-nt",  # No timestamps in output
    ]

    debug(f"Running whisper.cpp", cmd=" ".join(cmd))

    start_time = time.perf_counter()

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=60,
        )
        elapsed_ms = (time.perf_counter() - start_time) * 1000

        if result.returncode != 0:
            error_msg = result.stderr.strip() or f"whisper.cpp exited with code {result.returncode}"
            error("STT failed", error=error_msg)
            return STTResult(
                transcript="",
                time_ms=elapsed_ms,
                success=False,
                error=error_msg,
            )

        # Extract transcript from output (whisper.cpp outputs to stdout)
        transcript = result.stdout.strip()

        info("STT complete", time_ms=f"{elapsed_ms:.0f}", chars=len(transcript))

        return STTResult(
            transcript=transcript,
            time_ms=elapsed_ms,
            success=True,
        )

    except FileNotFoundError:
        return STTResult(
            transcript="",
            time_ms=0,
            success=False,
            error=f"whisper.cpp binary not found: {config.WHISPER_CPP_PATH}. Install whisper.cpp first.",
        )
    except subprocess.TimeoutExpired:
        return STTResult(
            transcript="",
            time_ms=60000,
            success=False,
            error="STT timed out after 60 seconds",
        )
    except Exception as e:
        return STTResult(
            transcript="",
            time_ms=0,
            success=False,
            error=str(e),
        )
