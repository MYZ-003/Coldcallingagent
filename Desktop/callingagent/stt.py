from faster_whisper import WhisperModel

print("Loading Whisper model...")
model = WhisperModel("tiny.en", device="cpu", compute_type="int8")
print("Whisper ready.")

def transcribe(audio_path: str) -> str:
    segments, _ = model.transcribe(
        audio_path,
        language="en",
        vad_filter=True,          # cuts silence automatically
        vad_parameters=dict(min_silence_duration_ms=500)
    )
    return " ".join(s.text for s in segments).strip()

if __name__ == "__main__":
    # Test with the audio we just generated
    result = transcribe("test_final.wav")
    print(f"Transcribed: {result}")