import numpy as np
import soundfile as sf
import io
import threading
import queue
from fastrtc import StreamHandler, Stream
from brain import think
from tts import speak
from stt import transcribe

class ColdCallHandler(StreamHandler):
    def __init__(self):
        super().__init__()
        self.conversation = []          # persists entire call — never resets
        self.speaking = False           # is Sarah currently speaking?
        self.speak_thread = None
        self.interrupt_flag = threading.Event()
        self.audio_queue = queue.Queue()
        self.input_buffer = []
        self.sample_rate = 16000

    def receive(self, frame: tuple[int, np.ndarray]):
        """Called for every incoming audio chunk from the lead."""
        sr, audio = frame
        self.sample_rate = sr

        # INTERRUPTION — lead speaks while Sarah is talking
        if self.speaking and self._has_voice(audio):
            print("[INTERRUPTED] Lead spoke — stopping Sarah")
            self.interrupt_flag.set()   # signal TTS to stop
            self.speaking = False

        # Buffer incoming audio
        self.input_buffer.append(audio)

    def _has_voice(self, audio: np.ndarray, threshold=0.02) -> bool:
        """Simple energy-based voice detection."""
        return float(np.abs(audio).mean()) > threshold

    def _buffer_has_speech(self) -> bool:
        if len(self.input_buffer) < 8:   # need at least ~0.5s
            return False
        combined = np.concatenate(self.input_buffer)
        return self._has_voice(combined, threshold=0.015)

    def emit(self):
        """Called continuously — return audio chunks to send to lead."""
        # If there's audio queued to send, stream it chunk by chunk
        try:
            chunk = self.audio_queue.get_nowait()
            if chunk is None:           # sentinel — Sarah finished speaking
                self.speaking = False
                return None
            return chunk
        except queue.Empty:
            return None

    def _process_speech(self):
        """Run STT → LLM → TTS pipeline in background thread."""
        # Grab buffered audio
        audio_data = np.concatenate(self.input_buffer)
        self.input_buffer = []

        # STT
        sf.write("temp_input.wav", audio_data, self.sample_rate)
        user_text = transcribe("temp_input.wav")
        if not user_text.strip():
            return
        print(f"\n[LEAD]: {user_text}")

        # LLM — conversation history is always preserved
        reply_text = think(self.conversation, user_text)
        print(f"[SARAH]: {reply_text}")

        # TTS
        self.interrupt_flag.clear()
        self.speaking = True
        out_path = speak(reply_text, "reply.wav")
        audio_out, sr = sf.read(out_path, dtype="float32")

        # Split into chunks and queue them
        chunk_size = sr // 10           # 100ms chunks
        for i in range(0, len(audio_out), chunk_size):
            if self.interrupt_flag.is_set():
                print("[SARAH stopped mid-sentence]")
                break
            chunk = audio_out[i:i+chunk_size]
            self.audio_queue.put((sr, chunk))

        self.audio_queue.put(None)      # signal end of speech

    def on_pause(self, pause_duration: float):
        """Called by fastrtc when lead stops speaking."""
        if pause_duration < 0.4:        # ignore very short pauses
            return
        if not self._buffer_has_speech():
            return
        if self.speak_thread and self.speak_thread.is_alive():
            return                      # already processing

        # Process in background so audio stream stays live
        self.speak_thread = threading.Thread(
            target=self._process_speech, daemon=True
        )
        self.speak_thread.start()

    def copy(self):
        return ColdCallHandler()


stream = Stream(
    handler=ColdCallHandler(),
    modality="audio",
    mode="send-receive"
)

if __name__ == "__main__":
    print("Starting cold call agent...")
    print("Open the browser tab, click the mic, and talk.")
    stream.ui.launch()