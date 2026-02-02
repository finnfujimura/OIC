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


def _format_prompt_llama3(user_prompt: str, system_prompt: Optional[str] = None) -> str:
    """Format prompt using Llama 3 chat template."""
    # <|begin_of_text|><|start_header_id|>system<|end_header_id|>\n\n{system_prompt}<|eot_id|><|start_header_id|>user<|end_header_id|>\n\n{user_prompt}<|eot_id|><|start_header_id|>assistant<|end_header_id|>\n\n
    parts = ["<|begin_of_text|>"]
    if system_prompt:
        parts.append(f"<|start_header_id|>system<|end_header_id|>\n\n{system_prompt}<|eot_id|>")
    parts.append(f"<|start_header_id|>user<|end_header_id|>\n\n{user_prompt}<|eot_id|>")
    parts.append("<|start_header_id|>assistant<|end_header_id|>\n\n")
    return "".join(parts)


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

    # Format prompt with Llama 3 template
    formatted_prompt = _format_prompt_llama3(prompt, system_prompt)

    # Write prompt to temp file (avoids shell escaping issues with newlines)
    import tempfile
    prompt_file = Path(tempfile.mktemp(suffix=".txt", dir=config.TEMP_DIR))
    prompt_file.write_text(formatted_prompt, encoding="utf-8")

    # Build command with proper options for non-interactive mode
    cmd = [
        config.LLAMA_CPP_PATH,
        "-m", str(model_path),
        "-f", str(prompt_file),  # Read prompt from file
        "-n", str(config.LLM_MAX_TOKENS),
        "-c", str(config.LLM_CONTEXT_SIZE),
        "-t", str(config.LLM_THREADS),
        "--temp", str(config.LLM_TEMPERATURE),
        "--single-turn",      # Exit after one response
        "--simple-io",        # Better subprocess compatibility
    ]

    debug("Running llama.cpp", prompt_len=len(prompt))

    start_time = time.perf_counter()

    try:  # noqa: SIM105 - need finally for cleanup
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
        
        response = raw_output # Default to full output if no match

        # Try to extract just the response using regex for Llama 3
        # Pattern 1: Standard case - everything after the LAST assistant header
        # <|start_header_id|>assistant<|end_header_id|>
        match_standard = re.search(
            r".*<\|start_header_id\|>assistant<\|end_header_id\|>(.+?)\[ Prompt:",
            raw_output,
            re.DOTALL | re.MULTILINE
        )
        
        # Pattern 2: Truncated case - llama.cpp cut off the prompt
        match_truncated = re.search(
            r".*\.\.\. \(truncated\)(.+?)\[ Prompt:",
            raw_output,
            re.DOTALL | re.MULTILINE
        )
        
        if match_standard:
            response = match_standard.group(1).strip()
        elif match_truncated:
            response = match_truncated.group(1).strip()
        else:
            # Fallback for when [ Prompt: stats are missing or different format
            alt_match = re.search(r".*<\|start_header_id\|>assistant<\|end_header_id\|>(.+?)Exiting", raw_output, re.DOTALL | re.MULTILINE)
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
    finally:
        # Clean up temp prompt file
        if prompt_file.exists():
            prompt_file.unlink()
