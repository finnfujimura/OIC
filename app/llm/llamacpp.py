"""Llama.cpp subprocess wrapper for LLM inference."""

import subprocess
import time
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from app import config
from app.util.log import debug, info, error


@dataclass
class LLMResult:
    """Result from LLM inference."""

    response: str
    time_ms: float
    tokens_per_sec: float
    success: bool
    error: Optional[str] = None


def generate(prompt: str, system_prompt: Optional[str] = None) -> LLMResult:
    """
    Generate a response using llama.cpp.

    Args:
        prompt: User prompt/query
        system_prompt: Optional system prompt for context

    Returns:
        LLMResult with response and timing metrics
    """
    model_path = Path(config.LLM_MODEL)
    if not model_path.exists():
        return LLMResult(
            response="",
            time_ms=0,
            tokens_per_sec=0,
            success=False,
            error=f"LLM model not found: {model_path}. Download with scripts/download_models.sh",
        )

    # Build command with proper options for non-interactive mode
    cmd = [
        config.LLAMA_CPP_PATH,
        "-m", str(model_path),
        "-p", prompt,
        "-n", str(config.LLM_MAX_TOKENS),
        "-c", str(config.LLM_CONTEXT_SIZE),
        "-t", str(config.LLM_THREADS),
        "--temp", str(config.LLM_TEMPERATURE),
        "--single-turn",      # Exit after one response
        "--simple-io",        # Better subprocess compatibility
        "--no-display-prompt",
    ]

    # Add system prompt if provided
    if system_prompt:
        cmd.extend(["-sys", system_prompt])

    debug("Running llama.cpp", prompt_len=len(prompt))

    start_time = time.perf_counter()

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=120,
        )
        elapsed_ms = (time.perf_counter() - start_time) * 1000

        if result.returncode != 0:
            error_msg = result.stderr.strip() or f"llama.cpp exited with code {result.returncode}"
            error("LLM failed", error=error_msg)
            return LLMResult(
                response="",
                time_ms=elapsed_ms,
                tokens_per_sec=0,
                success=False,
                error=error_msg,
            )

        raw_output = result.stdout.strip()

        # Parse out just the response from llama.cpp output
        # Output format: banner + "> prompt\n\nresponse\n\n[ Prompt: X t/s | Generation: Y t/s ]"
        response = raw_output

        # Try to extract just the response using regex
        # Pattern: everything between "> prompt" line and "[ Prompt:" timing line
        response_match = re.search(
            r"^> .+?\n\n(.+?)\n\n\[ Prompt:",
            raw_output,
            re.DOTALL | re.MULTILINE
        )
        if response_match:
            response = response_match.group(1).strip()
        else:
            # Fallback: try to find content after "> " and before "Exiting"
            alt_match = re.search(r"^> .+?\n\n(.+?)\n\nExiting", raw_output, re.DOTALL | re.MULTILINE)
            if alt_match:
                response = alt_match.group(1).strip()

        # Try to parse tokens/sec from stdout (llama.cpp outputs stats there with --simple-io)
        tokens_per_sec = 0.0
        # Look for pattern like "Generation: XX.X t/s"
        match = re.search(r"Generation:\s*(\d+\.?\d*)\s*t/s", raw_output)
        if not match:
            # Also check stderr
            match = re.search(r"(\d+\.?\d*)\s*tokens per second", result.stderr)
        if match:
            tokens_per_sec = float(match.group(1))

        info(
            "LLM complete",
            time_ms=f"{elapsed_ms:.0f}",
            tokens_per_sec=f"{tokens_per_sec:.1f}",
            response_len=len(response),
        )

        return LLMResult(
            response=response,
            time_ms=elapsed_ms,
            tokens_per_sec=tokens_per_sec,
            success=True,
        )

    except FileNotFoundError:
        return LLMResult(
            response="",
            time_ms=0,
            tokens_per_sec=0,
            success=False,
            error=f"llama.cpp binary not found: {config.LLAMA_CPP_PATH}. Install llama.cpp first.",
        )
    except subprocess.TimeoutExpired:
        return LLMResult(
            response="",
            time_ms=120000,
            tokens_per_sec=0,
            success=False,
            error="LLM timed out after 120 seconds",
        )
    except Exception as e:
        return LLMResult(
            response="",
            time_ms=0,
            tokens_per_sec=0,
            success=False,
            error=str(e),
        )
