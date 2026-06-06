FFMPEG = "./ffmpeg.exe"
from kokoro_onnx import Kokoro
import soundfile as sf
import subprocess
import tempfile
import os

kokoro = Kokoro(
   r"./kokoro-model/kokoro-v1.0.fp16.onnx",
    r"./kokoro-model/voices-v1.0.bin"
)
OFFICE_BG = "./officeambiance.wav"          # your ambiance.wav

def speak(text: str, output_path: str = "response.wav") -> str:
    # Step 1 — generate voice (blended af_sky + af_sarah = warmer, less robotic)
    samples, sr = kokoro.create(
        text,
        voice="af_sky",       # af_sky, af_nicole, or blend below
        speed=0.90,           # slightly slower = more natural on calls
        lang="en-us"
    )

    # Save raw voice
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        raw = tmp.name
    sf.write(raw, samples, sr)

    # mixing office ambiance
    if os.path.exists(OFFICE_BG):
        subprocess.run([
        FFMPEG, "-y",
        "-i", raw,
        "-stream_loop", "-1",
        "-i", OFFICE_BG,
        "-filter_complex", "[1:a]volume=-26dB[bg];[0:a][bg]amix=inputs=2:duration=first:dropout_transition=1[out]",
        "-map", "[out]",
        "-ar", "24000",
        "-ac", "1",
        output_path
        ], check=True, capture_output=True)
        os.unlink(raw)
    else:
        os.rename(raw, output_path)

    return output_path 

if __name__ == "__main__":
    speak("Hi, this is Sarah calling from verticode. Is now a good time to talk? iwas wondering you really have a bad website and we speacilize in building websites how about we join hands become something great", "test_final.wav")
    print("Done — listen to test_final.wav")