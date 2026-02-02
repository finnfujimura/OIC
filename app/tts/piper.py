"""Piper subprocess wrapper for text-to-speech."""

import subprocess
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from app import config
from app.util.log import debug, info, error
from app.util.files import temp_wav_path


@dataclass
class TTSResult:
    """Result from text-to-speech synthesis."""

    wav_path: Optional[Path]
    time_ms: float
    success: bool
    error: Optional[str] = None


def synthesize(text: str, output_path: Optional[Path] = None) -> TTSResult:
    """
    Synthesize speech from text using Piper.

    Args:
        text: Text to convert to speech
        output_path: Optional output WAV path (auto-generated if None)

    Returns:
        TTSResult with WAV path and timing metrics
    """
    if not text.strip():
        return TTSResult(
            wav_path=None,
            time_ms=0,
            success=False,
            error="Empty text provided",
        )

    model_path = Path(config.PIPER_MODEL)
    if not model_path.exists():
        return TTSResult(
            wav_path=None,
            time_ms=0,
            success=False,
            error=f"Piper model not found: {model_path}. Download with scripts/download_models.sh",
        )

    if output_path is None:
        output_path = temp_wav_path("tts")

    cmd = [
        config.PIPER_PATH,
        "--model", str(model_path),
        "--output_file", str(output_path),
    ]

    # Add config file if it exists
    config_path = Path(config.PIPER_CONFIG)
    if config_path.exists():
        cmd.extend(["--config", str(config_path)])

    debug("Running piper", text_len=len(text))

    start_time = time.perf_counter()

    try:
        result = subprocess.run(
            cmd,
            input=text,
            capture_output=True,
            text=True,
            timeout=60,
        )
        elapsed_ms = (time.perf_counter() - start_time) * 1000

        if result.returncode != 0:
            error_msg = result.stderr.strip() or f"piper exited with code {result.returncode}"
            error("TTS failed", error=error_msg)
            return TTSResult(
                wav_path=None,
                time_ms=elapsed_ms,
                success=False,
                error=error_msg,
            )

        if not output_path.exists():
            return TTSResult(
                wav_path=None,
                time_ms=elapsed_ms,
                success=False,
                error="Piper did not create output file",
            )

        info("TTS complete", time_ms=f"{elapsed_ms:.0f}", output=str(output_path))

        return TTSResult(
            wav_path=output_path,
            time_ms=elapsed_ms,
            success=True,
        )

    except FileNotFoundError:
        return TTSResult(
            wav_path=None,
            time_ms=0,
            success=False,
            error=f"piper binary not found: {config.PIPER_PATH}. Install piper first.",
        )
    except subprocess.TimeoutExpired:
        return TTSResult(
            wav_path=None,
            time_ms=60000,
            success=False,
            error="TTS timed out after 60 seconds",
        )
    except Exception as e:
        return TTSResult(
            wav_path=None,
            time_ms=0,
            success=False,
            error=str(e),
        )
