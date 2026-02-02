"""Main orchestrator for the offline voice field assistant.

Push-to-talk loop: SPACE → record → STT → LLM → TTS → playback
"""

import argparse
import sys
import time
from pathlib import Path

# Add project root to Python path for direct script execution
_project_root = Path(__file__).parent.parent
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

# Platform-specific key handling
if sys.platform == "win32":
    import keyboard

    def is_key_pressed(key: str) -> bool:
        return keyboard.is_pressed(key)

    def wait_for_key_press(key: str) -> None:
        keyboard.wait(key)

    def is_key_released(key: str) -> bool:
        return not keyboard.is_pressed(key)
else:
    from pynput import keyboard as pynput_kb

    _pressed_keys = set()
    _listener = None

    def _on_press(key):
        try:
            _pressed_keys.add(key.char)
        except AttributeError:
            _pressed_keys.add(key)

    def _on_release(key):
        try:
            _pressed_keys.discard(key.char)
        except AttributeError:
            _pressed_keys.discard(key)

    def _ensure_listener():
        global _listener
        if _listener is None:
            _listener = pynput_kb.Listener(on_press=_on_press, on_release=_on_release)
            _listener.start()

    def is_key_pressed(key: str) -> bool:
        _ensure_listener()
        if key == "space":
            return pynput_kb.Key.space in _pressed_keys
        return key in _pressed_keys

    def wait_for_key_press(key: str) -> None:
        _ensure_listener()
        while not is_key_pressed(key):
            time.sleep(0.05)

    def is_key_released(key: str) -> bool:
        return not is_key_pressed(key)


from app import config
from app.state import ConversationState
from app.audio import devices, record_audio, record_until_release, play_wav
from app.stt import transcribe
from app.llm import generate
from app.tts import synthesize
from app.rag import retrieve
from app.util import cleanup_temp, cleanup_file
from app.util.log import info, error, set_level


# Keywords that trigger RAG retrieval
RAG_TRIGGER_KEYWORDS = {
    "how", "fix", "repair", "start", "build", "make", "create",
    "survive", "emergency", "first aid", "wound", "fire", "water",
    "shelter", "help", "treat", "stop", "bleeding", "hypothermia",
    "purify", "filter", "safe", "danger"
}


def should_use_rag(query: str) -> bool:
    """Determine if query should trigger RAG retrieval."""
    query_lower = query.lower()
    return any(keyword in query_lower for keyword in RAG_TRIGGER_KEYWORDS)


def run_voice_loop():
    """Main push-to-talk voice assistant loop."""
    print("\n=== Offline Voice Field Assistant ===")
    print(f"Hold [{config.PTT_KEY.upper()}] to speak, release to process")
    print("Press Ctrl+C to exit\n")

    state = ConversationState()

    # Cleanup old temp files on startup
    removed = cleanup_temp(max_age_seconds=3600)
    if removed:
        info(f"Cleaned up {removed} old temp files")

    while True:
        try:
            # Wait for push-to-talk
            print(f">> Waiting... (hold {config.PTT_KEY.upper()} to speak)")
            wait_for_key_press(config.PTT_KEY)

            # Small delay to ensure key is fully pressed
            time.sleep(0.05)

            # Record while key is held
            wav_path = record_until_release(
                is_pressed=lambda: is_key_pressed(config.PTT_KEY),
                max_duration=30.0,
            )

            print(">> Processing speech...")

            # STT: Convert speech to text
            stt_result = transcribe(wav_path)
            cleanup_file(wav_path)

            if not stt_result.success:
                print(f"!! STT Error: {stt_result.error}")
                continue

            transcript = stt_result.transcript.strip()
            if not transcript:
                print(">> No speech detected, try again")
                continue

            print(f">> You said: {transcript}")
            state.add_user_message(transcript)

            # LLM: Generate response
            print(">> Thinking...")
            context = state.get_context_prompt()
            
            # RAG: Retrieve relevant knowledge if this is a technical question
            rag_context = ""
            if should_use_rag(transcript):
                info("RAG triggered", query=transcript[:50])
                chunks = retrieve(transcript)
                if chunks:
                    rag_context = "Reference Information:\n" + "\n---\n".join(chunks) + "\n\n"
                    info("RAG retrieved", chunks=len(chunks))
            
            full_prompt = rag_context + context + transcript

            llm_result = generate(
                prompt=full_prompt,
                system_prompt=state.get_full_system_prompt(),
            )

            if not llm_result.success:
                print(f"!! LLM Error: {llm_result.error}")
                continue

            response = llm_result.response.strip()
            if not response:
                print(">> No response generated")
                continue

            print(f"\n>> Response:\n{response}\n")
            state.add_assistant_message(response)

            # TTS: Convert response to speech
            print(">> Generating speech...")
            tts_result = synthesize(response)

            if not tts_result.success:
                print(f"!! TTS Error: {tts_result.error}")
                continue

            # Play the response
            play_wav(tts_result.wav_path)
            cleanup_file(tts_result.wav_path)

            # Print timing summary
            total_ms = stt_result.time_ms + llm_result.time_ms + tts_result.time_ms
            print(f"\n[Timing] STT: {stt_result.time_ms:.0f}ms | "
                  f"LLM: {llm_result.time_ms:.0f}ms ({llm_result.tokens_per_sec:.1f} tok/s) | "
                  f"TTS: {tts_result.time_ms:.0f}ms | "
                  f"Total: {total_ms:.0f}ms\n")

        except KeyboardInterrupt:
            print("\n\nExiting...")
            break
        except Exception as e:
            error("Error in voice loop", err=str(e))
            print(f"!! Error: {e}")
            continue


def main():
    """Entry point with argument parsing."""
    parser = argparse.ArgumentParser(
        description="Offline Voice Field Assistant",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--list-devices",
        action="store_true",
        help="List available audio devices and exit",
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug logging",
    )

    args = parser.parse_args()

    if args.debug:
        set_level("DEBUG")

    if args.list_devices:
        devices.print_devices()
        return

    run_voice_loop()


if __name__ == "__main__":
    main()
