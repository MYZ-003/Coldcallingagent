import asyncio
import soundfile as sf
import numpy as np
from stt import transcribe
from tts import speak
from brain import think
import tempfile, os

LEAD_CONTEXT = {
    "name": "John",
    "company": "ABC Corp",
    "industry": "retail",
    "source": "LinkedIn"
}

FILLER_RESPONSES = [
    "Sure, absolutely...",
    "That's a good question...",
    "Let me think...",
]

async def run_call(lead: dict):
    conversation = []
    turn = 0
    max_turns = 8

    print(f"Starting call with {lead['name']} at {lead['company']}")

    # Opening line
    opening = f"Hi, is this {lead['name']}? This is Sarah from [Company] — did I catch you at an okay time?"
    
    while turn < max_turns:
        # Speak
        text_to_say = opening if turn == 0 else reply
        audio_path = speak(text_to_say, f"turn_{turn}.wav")
        print(f"[AGENT]: {text_to_say}")

        # TODO: stream audio_path over fastrtc to the call here
        # For now we simulate lead response via input()
        lead_speech = input(f"[LEAD responds]: ")

        if not lead_speech.strip():
            continue

        # Think
        reply = think(conversation, lead_speech)
        print(f"[THINKING] -> {reply}")

        # End call if agent said goodbye
        if any(word in reply.lower() for word in ["goodbye", "take care", "have a great"]):
            speak(reply, f"turn_{turn}_final.wav")
            print("[CALL ENDED]")
            break

        turn += 1

    return {"turns": turn, "transcript": conversation}

if __name__ == "__main__":
    result = asyncio.run(run_call(LEAD_CONTEXT))
    print("\nCall transcript:")
    for msg in result["transcript"]:
        print(f"  {msg['role']}: {msg['content']}")