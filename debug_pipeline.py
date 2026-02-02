"""Debug script to test each component of the voice pipeline."""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

def test_audio_recording():
    """Test 1: Record 3 seconds of audio."""
    print("\n=== TEST 1: Audio Recording ===")
    print("Recording 3 seconds of audio... SPEAK NOW!")

    from app.audio import record_audio
    wav_path = record_audio(duration=3.0)

    print(f"Saved to: {wav_path}")
    print(f"File exists: {wav_path.exists()}")
    if wav_path.exists():
        size = wav_path.stat().st_size
        print(f"File size: {size} bytes")
        if size < 1000:
            print("WARNING: File is very small - might be silence")
        return wav_path
    return None


def test_stt(wav_path):
    """Test 2: Transcribe the recorded audio."""
    print("\n=== TEST 2: Speech-to-Text ===")

    from app.stt import transcribe
    result = transcribe(wav_path)

    print(f"Success: {result.success}")
    print(f"Time: {result.time_ms:.0f}ms")
    print(f"Transcript: '{result.transcript}'")
    if result.error:
        print(f"Error: {result.error}")

    return result.transcript if result.success else None


def test_llm(prompt):
    """Test 3: Generate LLM response."""
    print("\n=== TEST 3: LLM Response ===")

    from app.llm import generate
    result = generate(prompt, system_prompt="You are a helpful assistant. Be brief.")

    print(f"Success: {result.success}")
    print(f"Time: {result.time_ms:.0f}ms")
    print(f"Tokens/sec: {result.tokens_per_sec:.1f}")
    print(f"Response: '{result.response}'")
    if result.error:
        print(f"Error: {result.error}")

    return result.response if result.success else None


def test_tts(text):
    """Test 4: Convert text to speech."""
    print("\n=== TEST 4: Text-to-Speech ===")

    from app.tts import synthesize
    result = synthesize(text)

    print(f"Success: {result.success}")
    print(f"Time: {result.time_ms:.0f}ms")
    print(f"WAV path: {result.wav_path}")
    if result.error:
        print(f"Error: {result.error}")

    return result.wav_path if result.success else None


def test_playback(wav_path):
    """Test 5: Play audio."""
    print("\n=== TEST 5: Audio Playback ===")

    from app.audio import play_wav
    print(f"Playing: {wav_path}")
    success = play_wav(wav_path)
    print(f"Playback success: {success}")
    return success


def main():
    print("=" * 50)
    print("VOICE PIPELINE DEBUG")
    print("=" * 50)

    # Test 1: Record audio
    wav_path = test_audio_recording()
    if not wav_path:
        print("\nFAILED at recording step")
        return

    input("\nPress Enter to continue to STT test...")

    # Test 2: Transcribe
    transcript = test_stt(wav_path)
    if not transcript:
        print("\nFAILED at STT step - no transcript")
        # Let's check if the audio file has content
        print("\nLet's play back your recording to verify it captured audio:")
        test_playback(wav_path)
        return

    input("\nPress Enter to continue to LLM test...")

    # Test 3: LLM
    response = test_llm(transcript)
    if not response:
        print("\nFAILED at LLM step")
        return

    input("\nPress Enter to continue to TTS test...")

    # Test 4: TTS
    tts_wav = test_tts(response)
    if not tts_wav:
        print("\nFAILED at TTS step")
        return

    input("\nPress Enter to play the response...")

    # Test 5: Playback
    test_playback(tts_wav)

    print("\n" + "=" * 50)
    print("ALL TESTS PASSED!")
    print("=" * 50)


if __name__ == "__main__":
    main()
