# setup.py
import os
import subprocess
import sys

print("Step 1: Installing dependencies...")
subprocess.run(["uv", "sync"], check=True)

print("Step 2: Downloading Kokoro model...")
os.makedirs("kokoro-model", exist_ok=True)

import urllib.request
files = {
    "kokoro-model/kokoro-v1.0.fp16.onnx": "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.fp16.onnx",
    "kokoro-model/voices-v1.0.bin": "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin",
}
for path, url in files.items():
    if not os.path.exists(path):
        print(f"Downloading {path}...")
        urllib.request.urlretrieve(url, path)
    else:
        print(f"{path} already exists, skipping.")

print("Step 3: Downloading ffmpeg...")
if not os.path.exists("ffmpeg.exe"):
    urllib.request.urlretrieve(
        "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip",
        "ffmpeg.zip"
    )
    import zipfile
    with zipfile.ZipFile("ffmpeg.zip") as z:
        for f in z.namelist():
            if f.endswith("ffmpeg.exe") and "bin" in f:
                with z.open(f) as src, open("ffmpeg.exe", "wb") as dst:
                    dst.write(src.read())
    os.remove("ffmpeg.zip")

print("\nAll done! Now set your GROQ_API_KEY and run: uv run python main.py")